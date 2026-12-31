
import ollama
import time

prompt = "Explain hybrid retrieval in RAG in approximately 150 words."

start = time.time()

response = ollama.generate(
    model="qwen3.5:4b",
    prompt=prompt,
    options={
        "num_ctx": 4096,
        "num_predict": 200,
    }
)

total_time = time.time() - start

print("\nResponse:")
print(response)

print("\n--- BENCHMARK ---")
print("Total time:", round(total_time, 2), "seconds")
print("Prompt tokens:", response["prompt_eval_count"])
print("Generated tokens:", response["eval_count"])

if response["eval_duration"]:
    speed = response["eval_count"] / (response["eval_duration"] / 1e9)
    print("Generation speed:", round(speed, 2), "tokens/sec")

print("Prompt processing:", round(response["prompt_eval_duration"] / 1e9, 2), "seconds")
print("Model loading:", round(response["load_duration"] / 1e9, 2), "seconds")
