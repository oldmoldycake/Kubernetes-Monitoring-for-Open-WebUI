"""
title: Kubernetes monitoring
author: OldMoldyCake
author_url: https://github.com/oldmoldycake
git_url: https://github.com/oldmoldycake/Kubernetes-Monitoring-for-Open-WebUI
description: A tool that gets the system information for every selected server in a Kubernetes Cluster
required_open_webui_version: 0.7.1
requirements: kubernetes, paramiko
licence: MIT
"""

import os
import requests
from kubernetes import client,config
from kubernetes.utils import parse_quantity
from datetime import datetime
from pydantic import BaseModel, Field

class Tools:
    def __init__(self):
        
        #Try to load local config file if out of cluster and load from within if that fails
        try:
            config.load_kube_config()
            print("External Config Loaded")
        except config.ConfigException:
            config.load_incluster_config()
            print("Internal config loaded")
        
        self.v1_client = client.CoreV1Api()
        self.apps_v1_client = client.AppsV1Api()
        self.custom_api = client.CustomObjectsApi()

    # -- Namespace Info -- 
    def get_all_pods_by_namespace(self, namespace: str = None) -> dict:
        """
        Fetches comprhensive list of pods for all names spaces or the given one.

        RETURNS: Pod Name, Status, Node Assignment (Host), IP Address, Restart Counts, and Container Exit Codes.
        Use this to find WHERE a pod is running (Node Name) and its current health.
        """
        
        pods = []
        
        if namespace is not None:
            pods = self.v1_client.list_namespaced_pod(namespace=namespace).items
        else:
            pods = self.v1_client.list_pod_for_all_namespaces().items
        
                return {"Error": "No pods found in given namespace"}
            else:
                return {"Error": "No pods found in any namespace"}

        pod_info = {}
        
        #Populate info for each pod
        for pod in pods:
            name = pod.metadata.name 
            statuses = pod.status.container_statuses or []
            
            pod_info[name] = {
                "status": pod.status.phase,
                "ready conndition": pod.status.conditions[0].type,
                "pod age": pod.status.start_time.strftime("%b %d, %Y at %I:%M %p"),
                "restarts": sum(status.restart_count for status in statuses)
                "node": pod.spec.node_name,
                "pod_ip": pod.status.pod_ip,
                }
            pod_container_statuses = {}
            
            #Deal with each possible status for containers in the pod
            for container_status in (pod.status.container_statuses or []):
                container_name = f"Container: {container_status.name}" 
                pod_info[name][container_name] = {}

                #Handle if container is running
                if container_status.state.running is not None:
                    pod_info[name][container_name]["running since"] = container_status.state.running.started_at.strftime("%b %d, %Y at %I:%M %p")
                #Handle if container is terminated
                elif container_status.state.terminated is not None:    
                    pod_info[name][container_name]["container terminated"] = {
                            "exit_code": container_status.state.terminated.exit_code,
                            "finished_at": container_status.state.terminated.finished_at.strftime("%b %d, %Y at %I:%M %p"),
                            "message": container_status.state.terminated.message,
                            "reason": container_status.state.terminated.reason,
                            "signal": container_status.state.terminated.signal
                    }
                #handle if container is waiting
                elif container_status.state.waiting:
                    pod_info[name][container_name]["container waiting"] ={
                            "message": container_status.state.waiting.message,
                            "reason": container_status.state.waiting.reason
                    }

        return pod_info

    # -- Deployment Info --
    def get_all_deployments_by_namespace(self, namespace: str = None) -> dict:
        """
        Fetches a comprehensive list of deplyments for the given namespace or all namespaces

        Returns: Information about deployments including, namespace, generation, lables, deletion timestamp, finalizers, owner references, resource versionm, annotations
        """
        if namespace is not None:
            deployments = self.apps_v1_client.list_namespaced_deployment(namespace=namespace).items
        else:
            deployments = self.apps_v1_client.list_deployment_for_all_namespaces().items
        
        deployment_info = {}

        #Populate info for deployments
        for deployment in deployments:
            deployment_info[deployment.metadata.name] = {
                "Namespace": deployment.metadata.namespace,
                "Generation": deployment.metadata.generation,
                "Labels": deployment.metadata.labels,
                "Deletion Timestamp": deployment.metadata.deletion_timestamp,
                "Finalizers": deployment.metadata.deletion_timestamp,
                "Owner References": deployment.metadata.owner_references,
                "Resource Version": deployment.metadata.resource_version,
                "Annotations": deployment.metadata.annotations

            }
        return deployment_info


    # -- Node Info -- 
    def get_node_information(self) -> dict:
        """
            Fetch information on each node currently in the cluster.

            Returns: Information on the nodes including CPU usage, memory useage, role, status, creation time, pod CIDR, columes in use, and allocatable resources
        """

        nodes = self.v1_client.list_node()

        try:
            metrics_data = self.custom_api.list_cluster_custom_object(
                    group="metrics.k8s.io",
                    version="v1beta1",
                    plural="nodes"
            )
        except Exception as e:
            print(f"Error: Metriisc Server issues: {e}")
        metrics_map = {}
        try:

            metrics_data = self.custom_api.list_cluster_custom_object(
                group="metrics.k8s.io", version="v1beta1", plural="nodes"
            )
            metrics_map = {m['metadata']['name']: m['usage'] for m in metrics_data.get('items', [])}
        except Exception as e:
            print(f"Warning: Metrics Server not available or error fetching metrics: {e}")
        
        node_info = {}
        
        for node in nodes.items:
            name = node.metadata.name
            usage = metrics_map.get(name) 
    
            cpu_report = "Metrics Unavalable"
            mem_report = "Metrics unavalable"

            if usage:
                # Calculate CPU
                used_cpu = float(parse_quantity(usage['cpu']))
                total_cpu = float(parse_quantity(node.status.allocatable.get('cpu', '1')))
                cpu_percent = (used_cpu / total_cpu * 100) if total_cpu > 0 else 0
                cpu_report = f"{round(used_cpu, 2)}/{round(total_cpu, 2)} Cores ({int(cpu_percent)}%)"

                # Calculate Memory
                used_mem = float(parse_quantity(usage['memory']))
                total_mem = float(parse_quantity(node.status.allocatable.get('memory', '1')))
                used_gb = round(used_mem / (1024**3), 2)
                total_gb = round(total_mem / (1024**3), 2)
                mem_percent = (used_mem / total_mem * 100) if total_mem > 0 else 0
                mem_report = f"{used_gb}/{total_gb} GB ({int(mem_percent)}%)"

            #Populate return dict
            node_info[name] = {
                "Status": "Ready" if any(c.type == 'Ready' and c.status == 'True' for c in node.status.conditions) else "Not Ready",
                "Role": "Control Plane" if "node-role.kubernetes.io/control-plane" in node.metadata.labels else "Worker",
                "CPU Usage": cpu_report,
                "Memory Usage": mem_report,
                "Creation Time": node.metadata.creation_timestamp.strftime("%b %d, %Y"),
                "PodCIDR": node.spec.pod_cidr,
                "Allocatable": node.status.allocatable,
                "Volumes In Use": len(node.status.volumes_in_use) if node.status.volumes_in_use else 0
            }

        return node_info

