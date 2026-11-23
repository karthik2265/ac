import json
import time
import uuid

from kubernetes import client, config
from kubernetes.client.rest import ApiException

from models import Challenge
from settings import settings


def _k8s_clients() -> tuple[client.BatchV1Api, client.CoreV1Api]:
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()
    return client.BatchV1Api(), client.CoreV1Api()


def run_submission(challenge: Challenge, code: str) -> list[dict]:
    batch, core = _k8s_clients()

    job_name = f"ac-runner-{uuid.uuid4().hex[:12]}"
    ns = settings.k8s_namespace

    test_cases_json = json.dumps([
        {"input": tc.input, "expected": tc.expected}
        for tc in challenge.test_cases
    ])

    job = client.V1Job(
        metadata=client.V1ObjectMeta(name=job_name),
        spec=client.V1JobSpec(
            ttl_seconds_after_finished=300,
            backoff_limit=0,
            template=client.V1PodTemplateSpec(
                spec=client.V1PodSpec(
                    restart_policy="Never",
                    containers=[client.V1Container(
                        name="runner",
                        image=settings.runner_image,
                        image_pull_policy="IfNotPresent",
                        env=[
                            client.V1EnvVar(name="USER_CODE",        value=code),
                            client.V1EnvVar(name="TEST_CASES_JSON",  value=test_cases_json),
                        ],
                        volume_mounts=[client.V1VolumeMount(
                            name="kdb-license",
                            mount_path="/run/secrets/kx",
                            read_only=True,
                        )],
                    )],
                    volumes=[client.V1Volume(
                        name="kdb-license",
                        secret=client.V1SecretVolumeSource(secret_name="kdb-license"),
                    )],
                )
            ),
        ),
    )

    batch.create_namespaced_job(namespace=ns, body=job)

    # Poll until done or timeout
    deadline = time.monotonic() + settings.execution_timeout_seconds
    succeeded = False
    while time.monotonic() < deadline:
        status = batch.read_namespaced_job_status(name=job_name, namespace=ns).status
        if status.succeeded:
            succeeded = True
            break
        if status.failed:
            break
        time.sleep(0.5)

    # Read logs before cleanup
    logs = ""
    try:
        pods = core.list_namespaced_pod(namespace=ns, label_selector=f"job-name={job_name}")
        if pods.items:
            logs = core.read_namespaced_pod_log(
                name=pods.items[0].metadata.name, namespace=ns
            )
    except ApiException:
        pass

    # Best-effort cleanup
    try:
        batch.delete_namespaced_job(
            name=job_name, namespace=ns,
            body=client.V1DeleteOptions(propagation_policy="Foreground"),
        )
    except ApiException:
        pass

    if not succeeded and not logs.strip():
        return [
            {"passed": False, "error": "execution timed out"}
            for _ in challenge.test_cases
        ]

    try:
        return json.loads(logs.strip())
    except (json.JSONDecodeError, ValueError):
        return [
            {"passed": False, "error": "failed to parse runner output"}
            for _ in challenge.test_cases
        ]
