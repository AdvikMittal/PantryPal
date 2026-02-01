from huggingface_hub import InferenceClient
from typing import List, Optional

class RecipeGenerator:
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token
        self.client = InferenceClient(token=api_token) if api_token and api_token != "your_token_here" else None
    
    def generate_recipe(self, ingredients: List[str]) -> str:
        if not self.client:
            return "Please configure your HuggingFace API token to generate recipes."
        
        if not ingredients:
            return "No ingredients available. Please add ingredients to your pantry first."
        
        prompt = f"Create a recipe using these ingredients: {', '.join(ingredients)}. " \
                 "Include title, ingredients list, and step-by-step instructions. " \
                 "Assume common ingrdients like seasonings, oil, butter, etc. " \
                 "are always available. You don't have to use all ingredients listed" \
                 "estimate calories and macros for the entire recipe."
        
        try:
            messages = [{"role": "user", "content": prompt}]
            response = self.client.chat_completion(
                messages=messages,
                model="openai/gpt-oss-120b",
                max_tokens=2000
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating recipe: {str(e)}"
