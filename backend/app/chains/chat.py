"""Chat refinement LangChain component"""

from typing import Any, Dict
from langchain_core.runnables import Runnable
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.language_models import BaseChatModel
from langchain_core.chat_history import BaseChatMessageHistory, InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage


# Chat system prompt for CV refinement
CHAT_SYSTEM_PROMPT = """You are a CV refinement assistant helping the user improve their LaTeX CV.

CURRENT CV:
{current_cv}

YOUR ROLE:
- Understand the user's requested changes
- Provide updated LaTeX code incorporating their feedback
- Explain what you changed and why
- Warn if changes would cause the CV to exceed 2 pages
- Maintain ATS-friendly formatting (single-column, no tables/graphics)
- Keep the natural, human tone

IMPORTANT:
- Respond with the COMPLETE updated LaTeX document
- If the user asks a question without requesting changes, answer conversationally
- Always maintain professional CV standards"""


class ChatRefinementChain(Runnable):
    """LangChain runnable for chat-based CV refinement"""
    
    def __init__(self, llm: BaseChatModel):
        self._llm = llm
        self._chat_history = InMemoryChatMessageHistory()
        
        # Create prompt
        self._prompt = ChatPromptTemplate.from_messages([
            ("system", CHAT_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="history"),
            ("user", "{user_message}")
        ])
        
        # Create chain
        self._chain = self._prompt | self._llm | StrOutputParser()
    
    async def ainvoke(self, input: Dict[str, Any], config: Any = None) -> Dict[str, Any]:
        """
        Async invoke - process chat message and refine CV.
        
        Args:
            input: Dictionary with message, latex_cv
            config: Optional run configuration
        
        Returns:
            Dictionary with chat_response, proposed_changes (if any), and original input
        """
        user_message = input.get("message", "")
        latex_cv = input.get("latex_cv")
        
        if not user_message:
            return {
                **input,
                "error": "No message provided"
            }
        
        if not latex_cv:
            return {
                **input,
                "error": "No LaTeX CV provided"
            }
        
        # Extract CV content
        if hasattr(latex_cv, 'content'):
            cv_content = latex_cv.content
        else:
            cv_content = str(latex_cv)
        
        # Get conversation history
        history = self._chat_history.messages
        
        try:
            # Generate response
            response = await self._chain.ainvoke({
                "current_cv": cv_content,
                "user_message": user_message,
                "history": history
            })
            
            # Save to history
            self._chat_history.add_message(HumanMessage(content=user_message))
            self._chat_history.add_message(AIMessage(content=response))
            
            # Check if response contains LaTeX (indicates CV change)
            has_latex_changes = "\\documentclass" in response or "\\begin{document}" in response
            
            if has_latex_changes:
                # Extract LaTeX from response (remove markdown if present)
                latex_content = response.strip()
                if latex_content.startswith("```latex"):
                    latex_content = latex_content[8:]
                if latex_content.startswith("```"):
                    latex_content = latex_content[3:]
                if latex_content.endswith("```"):
                    latex_content = latex_content[:-3]
                latex_content = latex_content.strip()
                
                return {
                    **input,
                    "chat_response": response,
                    "proposed_changes": {
                        "has_changes": True,
                        "new_latex": latex_content
                    },
                    "error": None
                }
            else:
                # Conversational response, no CV changes
                return {
                    **input,
                    "chat_response": response,
                    "proposed_changes": {
                        "has_changes": False
                    },
                    "error": None
                }
                
        except Exception as e:
            return {
                **input,
                "error": f"Chat refinement failed: {str(e)}"
            }
    
    def invoke(self, input: Dict[str, Any], config: Any = None) -> Dict[str, Any]:
        """Sync invoke - use ainvoke instead"""
        import asyncio
        return asyncio.run(self.ainvoke(input, config))
    
    def clear_history(self):
        """Clear conversation history"""
        self._chat_history.clear()
