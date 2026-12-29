import json
from typing import Dict, Any
from openai import OpenAI
from config import MODEL_NAME, MAX_TOKENS, TEMPERATURE

class ChatGPTComparator:
    def __init__(
        self,
        model_name: str = MODEL_NAME,
        temperature: float = TEMPERATURE,
        max_tokens: int = MAX_TOKENS,
    ):
        self.client = OpenAI()
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens

    def compare_pdfs(self, pdf_contents: Dict[str, str]) -> Dict[str, Any]:
        pdf_names = list(pdf_contents.keys())
        
        if len(pdf_names) < 2:
            return {
                "error": "Comparison requires at least 2 PDF documents.",
                "pdf_names": pdf_names,
                "comparison": {}
            }

        doc_a_name = pdf_names[0]
        doc_b_name = pdf_names[1]
        
        # Truncate to avoid context limits (approx 15k chars is safe for 4o-mini)
        content_a = pdf_contents[doc_a_name][:20000]
        content_b = pdf_contents[doc_b_name][:20000]

        comparison = self._perform_detailed_comparison(doc_a_name, content_a, doc_b_name, content_b)

        return {
            "pdf_names": pdf_names,
            "comparison": comparison,
        }

    def _perform_detailed_comparison(self, name_a, text_a, name_b, text_b) -> Dict[str, Any]:
        
        system_prompt = """
        You are an advanced AI Data Analyst. You are given the raw text content of two PDF documents.
        
        Your Goal:
        1. **Analyze Structure:** Read through both documents and identify tables or data sections that represent the same information (even if formatting differs).
        2. **Compare Data:** For every matching table/section, compare the numerical values and text labels cell-by-cell.
        3. **Calculate Similarity:** Estimate a "Similarity Score" (0-100%) based on how much of the data matches exactly.
        
        Output strictly valid JSON with this structure:
        {
            "similarity_score": 95,
            "executive_summary": "A concise summary of the comparison, mentioning the overall match percentage and key differences.",
            "discrepancy_tables": [
                {
                    "title": "Table Name / Section Context",
                    "rows": [
                        {
                            "item": "Row Label / Context",
                            "value_a": "Value in Doc A",
                            "value_b": "Value in Doc B",
                            "status": "Mismatch" 
                        },
                         {
                            "item": "Row Label / Context",
                            "value_a": "Value in Doc A",
                            "value_b": "Value in Doc B",
                            "status": "Match"
                        }
                    ]
                }
            ],
            "key_observations": ["Observation 1", "Observation 2"]
        }
        
        Rules:
        - If values match, set status to 'Match'.
        - If values differ, set status to 'Mismatch'.
        - If a value exists in one but not the other, mark it as 'Missing in A' or 'Missing in B'.
        """

        user_prompt = f"""
        DATA FROM DOCUMENT A ({name_a}):
        {text_a}
        
        DATA FROM DOCUMENT B ({name_b}):
        {text_b}
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "")
                
            return json.loads(content)
            
        except Exception as e:
            return {
                "similarity_score": 0,
                "executive_summary": f"Error during AI analysis: {str(e)}",
                "discrepancy_tables": [],
                "key_observations": []
            }