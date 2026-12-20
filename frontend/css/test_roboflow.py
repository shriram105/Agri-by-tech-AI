from inference_sdk import InferenceHTTPClient

client = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com",
    api_key="YOUR_ROBOFLOW_API_KEY"
)

result = client.run_workflow(
    workspace_name="shrirams-workspace-yok3l",
    workflow_id="crop-weed-detection-7qyhy-o2zqs-1-rfdetr-seg-small-t1-vcrop-weed-detection-7qyhy-o2zqs-1-rfdetr-seg-small-t1-logic",
    images={"image": "weed_test.jpg"}
)

print(result)