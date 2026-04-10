import torch
from transformers import AutoTokenizer, AutoModelForCausalLM


class Model:
    def __init__(self, model_name, hf_token):
        self.model_name = model_name
        self.hf_token = hf_token

        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            dtype="auto",
            device_map="auto"
        )
        self.model.eval()

    def get_model_answers(self, messages):
        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        inputs = self.tokenizer(text, return_tensors="pt").to(self.model.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=256,
                do_sample=True,
                temperature=0.7,
                top_p=0.9
            )

        result = outputs[0][inputs["input_ids"].shape[1]:]
        answer = self.tokenizer.decode(result, skip_special_tokens=True)
        return answer


# model = Model('Qwen/Qwen2.5-1.5B-Instruct', '')
# messages = [
#     {"role": "system", "content": "You are a helpful assistant. Answer briefly and correctly."},
#     {"role": "user", "content": "How do I cook scrambled eggs?"}
# ]
#
#
# response = model.get_model_answers(messages)
# print(response)