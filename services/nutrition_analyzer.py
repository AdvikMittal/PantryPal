from huggingface_hub import InferenceClient
from typing import Optional, Dict

class NutritionAnalyzer:
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token
        self.client = InferenceClient(token=api_token) if api_token and api_token != "your_token_here" else None
    
    def analyze_ingredient(self, name: str, quantity: str) -> Dict:
        if not self.client:
            return {"error": "API token not configured"}
        
        prompt = f"Analyze this ingredient: {name} ({quantity}). Provide: 1) Macros (calories, protein, carbs, fat) 2) Health score (1-10, where 10 is healthiest). Format: Calories: X, Protein: Xg, Carbs: Xg, Fat: Xg, Health Score: X/10"
        
        try:
            messages = [{"role": "user", "content": prompt}]
            response = self.client.chat_completion(
                messages=messages,
                model="openai/gpt-oss-120b",
                max_tokens=150
            )
            
            content = response.choices[0].message.content
            return self._parse_nutrition(content)
        except Exception as e:
            return {"error": str(e)}
    
    def _parse_nutrition(self, content: str) -> Dict:
        result = {"macros": content, "health_score": 5}
        
        if "Health Score:" in content:
            try:
                score_part = content.split("Health Score:")[1].split("/")[0].strip()
                result["health_score"] = int(score_part)
            except:
                pass
        
        return result
