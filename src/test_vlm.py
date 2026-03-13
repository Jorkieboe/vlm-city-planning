import httpx
import base64
import asyncio

async def test_connection():
    print("Testing connection to LMstudio (http://localhost:1234)...")

    # Create a 1x1 transparent pixel as a dummy image
    dummy_image_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="

    payload = {
        "model": "Qwen3.5-36b-A3B", # [MODIFIED] Target model defined in README
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "What is in this image? Reply with one word: 'Success' if you see a pixel."},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{dummy_image_b64}"
                        }
                    }
                ]
            }
        ],
        "temperature": 0.0
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post("http://localhost:1234/v1/chat/completions", json=payload)
            if response.status_code == 200:
                print("Response from VLM:", response.json()['choices'][0]['message']['content'])
            else:
                print(f"Error: LMstudio returned {response.status_code}")
                print(response.text)
    except Exception as e:
        print(f"Connection Failed: {str(e)}")
        print("Ensure LMstudio is running on port 1234 and the model is loaded.")

if __name__ == "__main__":
    asyncio.run(test_connection())