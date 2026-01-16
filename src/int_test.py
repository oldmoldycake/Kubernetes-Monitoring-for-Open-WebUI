# test_k8s_functions.py
import sys
import os

# Add the current directory to Python path to import the module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    # Import the module
    import get_k8s_status_tool as k8s_tool
    
    # Create an instance of the Tools class
    tools = k8s_tool.Tools()
    
    print("=== Testing Kubernetes Status Tool Functions ===\n")
    
    # Test 1: get_all_pods_by_namespace
    print("1. Testing get_all_pods_by_namespace function:")
    try:
        result = tools.get_all_pods_by_namespace()
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 2: get_all_pods_by_namespace with specific namespace
    print("2. Testing get_all_pods_by_namespace with namespace 'default':")
    try:
        result = tools.get_all_pods_by_namespace(namespace="default")
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 3: get_all_deployments_by_namespace
    print("3. Testing get_all_deployments_by_namespace function:")
    try:
        result = tools.get_all_deployments_by_namespace()
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 4: get_all_deployments_by_namespace with specific namespace
    print("4. Testing get_all_deployments_by_namespace with namespace 'default':")
    try:
        result = tools.get_all_deployments_by_namespace(namespace="default")
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 5: get_node_information
    print("5. Testing get_node_information function:")
    try:
        result = tools.get_node_information()
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 6: create_namespace
    print("6. Testing create_namespace function:")
    try:
        result = tools.create_namespace("test-namespace")
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    print("=== Test completed ===")
    
except ImportError as e:
    print(f"Could not import the module: {e}")
    print("Make sure get_k8s_status_tool.py is in the same directory")
except Exception as e:
    print(f"Unexpected error: {e}")
