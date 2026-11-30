"""Ready-to-post captions (Instagram / TikTok / Facebook). Store-neutral: they point to the link in bio."""

INTROS = {
    "magic_square": ["Can you fill in this magic square? 🔢 Every row, column and diagonal adds up to the same number.",
                     "Magic square challenge! ✨ Fill in the gaps so every line has the same sum."],
    "fruit_equations": ["Fruit math! 🍎 Work out what each fruit is worth, then solve the last line. Careful, it's tricky!",
                        "Can you crack the fruit code? 🍓 Every fruit has its own value."],
    "number_pyramid": ["Number pyramid! 🔺 Each block is the sum of the two blocks below it. What's at the top?",
                       "Climb the pyramid! 🧗 Add the two blocks below to get the one above."],
    "sequence": ["What comes next? 🤔 Find the pattern and the missing number.",
                 "Spot the pattern! 🔍 Which number comes next?"],
    "balance_scales": ["Balance puzzle! ⚖️ All the scales are balanced. What goes on the last one?",
                       "Can you find the weight of each shape? ⚖️ Every scale is balanced."],
    "fraction_quiz": ["Fraction quiz! 🍕 What part is orange? A, B, C or D?",
                      "Quick fractions check! 🍫 Pick the right answer: A, B, C or D?"],
    "which_false": ["Only ONE of these is false. Can you spot it? 🕵️",
                    "Three are true, one is wrong. Which one? ✅❌"],
}
COMMENT = ["👇 Comment your answer!", "👇 Drop your answer in the comments!", "💬 Tell us your answer below!"]
APP = ["📲 Hundreds more puzzles in the Math Camp app. Link in bio!",
       "📲 Practice math the fun way with Math Camp. Link in bio!",
       "📲 Love puzzles like this? Get the Math Camp app. Link in bio!"]
FOLLOW = ["Follow for a new puzzle every day! 🧠", "New puzzle every day. Follow so you don't miss one! 🧠", ""]
TAGS = ["#mathpuzzle", "#brainteaser", "#mathforkids", "#kidsmath", "#mathchallenge", "#puzzle", "#homeschool",
        "#learningisfun", "#mathgames", "#riddles", "#elementarymath", "#mathisfun", "#braingames", "#logicpuzzle"]


def caption(rng, ptype):
    lines = [rng.choice(INTROS[ptype]), "", rng.choice(COMMENT), rng.choice(APP)]
    follow = rng.choice(FOLLOW)
    if follow:
        lines.append(follow)
    lines += ["", " ".join(["#mathcamp"] + rng.sample(TAGS, 6))]
    return "\n".join(lines)
