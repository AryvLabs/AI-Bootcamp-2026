from transformers import AutoTokenizer, AutoModelForCausalLM

tokenizer = AutoTokenizer.from_pretrained("gpt2")
model = AutoModelForCausalLM.from_pretrained("gpt2")

inputs = tokenizer("Explain AI in simple terms", return_tensors="pt")

output = model.generate(
    **inputs,
    max_length=50,
    temperature=0.7, 
    #top_k=50, 
    #top_p=0.9, 
    do_sample=True
)

print(tokenizer.decode(output[0], skip_special_tokens=True))