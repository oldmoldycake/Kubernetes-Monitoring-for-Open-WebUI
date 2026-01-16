"""
title: Kubernetes monitoring
author: OldMoldyCake
author_url: https://website.com
git_url: https://github.com/username/string-reverse.git
description: A tool that gets the system information for every selected server in a Kubernetes Cluster
required_open_webui_version: v7.1.0
requirements: kubernetes, paramiko
licence: MITk
"""

import os
import requests
from kubernetes import client,config
from datetime import datetime
from pydantic import BaseModel, Field

class Tools:
    def __init__(self):
        
        #Try to load local config file if out of cluster and load from within if that fails
        try:
            config.load_kube_config()
            print("External Config Loaded")
        except:
            config.load_incluster_config()
            print("Internal config loaded")
        
        self.v1_client = client.CoreV1Api()
        self.apps_v1_client = client.AppsV1Api()

    # -- Namespace Info -- 
    def get_all_pods_by_namespace(self, namespace: str = None) -> dict:
        """
            Fetches all currently running pods on the cluster. Will soft by name space if no namespace is given and if namespace is given will fetch all pods running in that namespace.
        """

        namespaces = [namespace] if namespace else [ns.metadata.name for ns in self.v1_client.list_namespace().items]
        pods = []
        if namespace is not None:
            pods = self.v1_client.list_namespaced_pod(namespace=namespace).items
        else:
            pods = self.v1_client.list_pod_for_all_namespaces().items
        pod_info = {}
        for pod in pods:
            print("hi")     
            name = pod.metadata.name 
            statuses = pod.status.container_statuses or []
            
            pod_info[name] = {
                "status": pod.status.phase,
                "ready conndition": pod.status.conditions[0].type,
                "pod age": pod.status.start_time.strftime("%b %d, %Y at %I:%M %p"),
                "restarts": sum(status.restart_count for status in statuses)
                }
            pod_container_statuses = {}
            
            for container_status in pod.status.container_statuses:
                container_name = f"Container: {container_status.name}" 
                pod_info[name][container_name] = {}
                if container_status.state.running is not None:
                    pod_info[name][container_name]["running since"] = container_status.state.running.started_at.strftime("%b %d, %Y at %I:%M %p")
                elif container_status.state.terminated is not None:    
                    pod_info[name][container_name]["container terminated"] = {
                            "exit_code": container_status.state.terminated.exit_code,
                            "finished_at": container_status.state.terminated.finished_at.strftime("%b %d, %Y at %I:%M %p"),
                            "message": container_status.state.terminated.message,
                            "reason": container_status.state.terminated.reason,
                            "signal": container_status.state.terminated.signal
                    }
                elif container_status.state.waiting:
                    pod_info[name][container_name]["container waiting"] ={
                            "message": container_status.state.waiting.message,
                            "reason": container_status.state.waiting.reason
                    }

        return pod_info

    # -- Deployment Info --
    def get_all_deployments_by_namespace(self, namespace: str = None) -> dict:
        
        namespaces = [namespace] if namespace else [ns.metadata.name for ns in self.v1_client.list_namespace().items]
    
        deployments = {}

        for namespace in namespaces.items:
            deployments[namespace] = []
            namespace_deployments = self.apps_v1_client.list_namespaced_deployment(namespace=namespace)

            for dep in namespace_deployments:
                deployments[namespace].append(dep.metadata.name)
        
        return deployments

    # -- Node Info -- 
    def get_node_information(self) -> dict:
        nodes = self.v1_client.list_node()
        node_info = {}
        
        for node in nodes.item:
            name = node.metadata.name

            cpu_capacity = node.status.capacity['cpu']
            memory_capacity = node.status.capacity['memory']

            internal_ip = "Unknown"
            for address in node.status.addresses:
                if address.type == "InternalIP":
                    internal_ip = address.address

            os_img = node.status.node_info.os_image

            node_info[name] = {
                    "cpu_usage": cpu_capacity, 
                    "memory_usage": memory_capcity,
                    "internal_ip": internal_ip,
                    "os_img": os_img
            }


            return node_info
    
    def create_namespace(self, new_namespace_name: str) -> str:
        try:
            namespace_body = {
                    "metadata": {"name": new_namespace_name}
            }
            core_api.create_namespace(body=namespace_body)
            return "Created new namespace"
        except:
            return "Failed to create namespace"



