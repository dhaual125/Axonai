"""Built-in capability class paths."""

BUILTIN_CAPABILITY_CLASSES: dict[str, str] = {
    "chat": "axonai.agents.chat.capability:ChatCapability",
    "deep_solve": "axonai.capabilities.solve.capability:DeepSolveCapability",
    "deep_question": "axonai.agents.question.capability:DeepQuestionCapability",
    "deep_research": "axonai.agents.research.capability:DeepResearchCapability",
    "math_animator": "axonai.agents.math_animator.capability:MathAnimatorCapability",
    "visualize": "axonai.agents.visualize.capability:VisualizeCapability",
    "mastery_path": "axonai.capabilities.mastery.capability:MasteryPathCapability",
}
