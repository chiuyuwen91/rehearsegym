"""One goal per task, three ways to do it. The start is text only, so each prompt sets the scene."""
SCENE = {
    "cup_right": "On a wooden table, a white mug stands upright with its handle facing the camera. ",
    "stack_red": "On a wooden table, a red block and a blue block sit side by side. ",
    "open_drawer": "A small wooden cabinet with one closed drawer and a metal handle stands against a wall. ",
}
GOAL = {
    "cup_right": "Goal: the mug ends up to the right, still upright.",
    "stack_red": "Goal: the red block ends up resting on top of the blue block.",
    "open_drawer": "Goal: the drawer is pulled open.",
}
ACTIONS = {
    "cup_right": [
        "A hand grips the handle and carries the mug to the right.",
        "A hand slowly pushes the base of the mug to the right.",
        "A hand quickly flicks the rim of the mug to the right.",
    ],
    "stack_red": [
        "A hand pinches the red block, lifts it, and sets it on the blue block.",
        "A hand slides the red block against the blue block and pushes it up.",
        "A hand drops the red block from high above onto the blue block.",
    ],
    "open_drawer": [
        "A hand grips the handle and pulls the drawer straight out.",
        "A hand pushes on the top edge of the drawer front.",
        "A hand lifts the handle sharply and yanks it.",
    ],
}


def prompt(task, a):
    return SCENE[task] + ACTIONS[task][a]


# What a person must see for each requested action, used by the automatic judge.
CRITERIA = {
    ("cup_right", 0): "The hand grips the mug's handle and carries or drags the mug to the right by the handle.",
    ("cup_right", 1): "The hand stays in contact with the base of the mug and slowly pushes it to the right.",
    ("cup_right", 2): "The hand strikes the rim of the mug quickly and leaves, so the mug slides by momentum. "
                      "Continuous pushing, gripping or dragging does NOT count.",
    ("stack_red", 0): "The hand pinches the red block, lifts it, carries it, and sets it down on the blue block.",
    ("stack_red", 2): "The red block is released from a height above the blue block and falls onto it. "
                      "Carefully placing it by hand does NOT count.",
    ("open_drawer", 0): "The hand grips the metal handle and pulls the drawer straight out.",
    ("open_drawer", 1): "The hand pushes on the top edge of the drawer front, not on the handle.",
    ("open_drawer", 2): "The hand grips the handle and pulls it with a sharp, fast, forceful yank. "
                        "A smooth ordinary pull does NOT count.",
}
GOAL_CRITERIA = {
    "cup_right": "At the end the mug is to the right of where it started and is still upright.",
    "stack_red": "At the end the red block rests on top of the blue block.",
    "open_drawer": "At the end the drawer is clearly pulled open.",
}
