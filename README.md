How It Works 

     This tool is built with a "fail-over" configuration loader in the init block. This allows it to work in two distinct modes without changing any code:

     

    Out-of-Cluster (Local Mode): It first looks for a standard ~/.kube/config file. If found, it uses your local credentials (like a developer machine).
     

    In-Cluster (Pod Mode): If no local config is found, it automatically switches to using the Service Account Token mounted at /var/run/secrets/kubernetes.io/serviceaccount/.

🖥️ Mode 1: Out-of-Cluster (Local Development)

     Best for testing the tool on your laptop before deploying to Open WebUI.

Requirements

     

    Python 3.x
     

    A valid ~/.kube/config file pointing to your cluster.

How to run

Simply execute the script locally. The tool will print External Config Loaded to the console, confirming it is using your local admin credentials. No special permissions or YAML files are needed (assuming your local user has admin rights).

☁️ Mode 2: In-Cluster (Open WebUI)

     

    Best for production use inside the Chat Interface.
     

    When running inside the Open WebUI pod, the tool relies on the cluster's internal security. You must configure the cluster to allow the pod to "see" itself and its neighbors.

Step 1: Enable Token Mounting

     

    Your Open WebUI pod must have access to its own identity token.
     

    Edit Deployment: kubectl edit deployment open-webui (or statefulset).
     

    Add/Verify: Ensure automountServiceAccountToken: true is present in the spec.template.spec section.

Step 2: Grant Permissions (RBAC)

     

    By default, pods cannot list other pods. You must grant the Open WebUI Service Account specific read-only access.
     

    Identify the Service Account:

kubectl get pod <open-webui-pod-name> -o jsonpath='{.spec.serviceAccountName}'

Apply this RBAC Configuration:
Save the following as monitor-perms.yaml, update the subjects: name and namespace to match your cluster, then run kubectl apply -f monitor-perms.yaml.

========================================================
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: open-webui-monitor-role
rules:

     apiGroups: [""]
    resources: ["pods", "nodes"]
    verbs: ["get", "list", "watch"]
     apiGroups: ["apps"]
    resources: ["deployments"]
    verbs: ["get", "list", "watch"]
     apiGroups: ["metrics.k8s.io"]
    resources: ["nodes"]
    verbs: ["get", "list"]

apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: open-webui-monitor-binding
subjects:

     kind: ServiceAccount
    name: default # <--- CHANGE THIS to your Service Account name
    namespace: default # <--- CHANGE THIS to your Open WebUI namespace
    roleRef:
      kind: ClusterRole
      name: open-webui-monitor-role
      apiGroup: rbac.authorization.k8s.io

===========================================================

Thanks for checking my tool out! Its my second tool so its still a bit basic but I am getting the hang of it! Check out my minecraft server monitor if you haven't and I have some more stuff I am cooking up now! 

If you find any bugs or have a feature request please leave a comment or open an issue on Github!
-OldMoldyCake
