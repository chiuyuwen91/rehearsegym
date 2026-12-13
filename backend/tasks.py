from .world_model import Action, Task

TASKS = [
    Task("jenga", "scenes/jenga.png", "The tower stays standing", (
        Action("Pull a middle block quickly", 0.15),
        Action("Slide a top block out slowly", 0.9),
        Action("Push the base block", 0.05))),
    Task("mug", "scenes/mug.png", "The mug reaches the shelf without spilling", (
        Action("Grab the rim and swing it up", 0.25),
        Action("Hold the handle and lift level", 0.85),
        Action("Slide it up the wall", 0.1))),
    Task("ladder", "scenes/ladder.png", "The box is retrieved with no fall", (
        Action("Stand on a swivel chair", 0.2),
        Action("Open the step ladder fully, then climb", 0.9),
        Action("Lean a closed ladder on the shelf", 0.35))),
]
