import logging
from typing import Any, Dict
from services.llm import GeminiService

logger = logging.getLogger("trip_planner.error_handler")

class ErrorHandler:
    @staticmethod
    def process_error(error: Exception, state: Dict[str, Any]) -> Dict[str, Any]:
        """Handle generic application errors and provide fallback responses."""
        error_msg = str(error)
        logger.error(f"Error occurred: {error_msg}")
        # Store error details in state
        state.setdefault("errors", []).append(error_msg)
        # Fallback response
        return {
            "status": "error",
            "message": "An unexpected error occurred. Please try again or check your configuration."
        }

    @staticmethod
    def handle_llm_error(error: Exception, state: Dict[str, Any]) -> Dict[str, Any]:
        """Handle LLM-specific errors with a fallback generation."""
        try:
            fallback = GeminiService().generate("Help me plan a trip")
            return {
                "status": "fallback",
                "message": fallback,
                "error": str(error)
            }
        except Exception as fallback_error:
            logger.error(f"Fallback LLM error: {fallback_error}")
            return {
                "status": "critical",
                "message": "Critical system failure. Verify API keys and network connectivity."
            }

    @staticmethod
    def validate_state(state: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that essential fields are present in the trip state."""
        required = ["destination", "budget", "duration_days"]
        missing = [k for k in required if not state.get(k)]
        if missing:
            return {
                "status": "invalid",
                "message": f"Missing required fields: {', '.join(missing)}"
            }
        return state