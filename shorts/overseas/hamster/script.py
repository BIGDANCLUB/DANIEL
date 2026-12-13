"""HM-002. Source column refers to FACTS.md or to an action specified in the brief."""

import re


def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)*", text.lower().replace("’", "'"))


LINES = []
BREAKS = []


def chapter():
    BREAKS.append(len(LINES))


def line(scene, source, text, heading="", label=""):
    LINES.append(
        dict(scene=scene, source=source, text=text, heading=heading, label=label)
    )


chapter()
line(
    "shop",
    "0/11",
    "Even a tiny wire cage, once you set a Syrian hamster inside,",
    "PET STORE",
)
line("first", "0", "is already a hamster home.", "")
line(
    "snag",
    "1",
    "But watch his foot. He takes a step. The whole nest follows!",
    "COTTON WOOL",
)
line("thread", "1", "Cotton can tangle around his ankle. Now he nearly swallows it!")
line(
    "replace",
    "1/13",
    "Cotton out. Unscented paper bedding in. Tear up some paper for his nest.",
)
line(
    "nest",
    "1",
    "Free feet! He gathers the strips, tucks them under his chin and curls up.",
)
line("paper", "1", "That's paper bedding.", label="PAPER BEDDING")
chapter()
line(
    "scratch",
    "2",
    "Now he wants to dig. Listen. He's already scratching plastic. No room for a tunnel!",
    "DIGGING",
)
line("base", "2", "Same floor space, but give the tray deeper sides.")
line(
    "fill",
    "2",
    "Pile in at least six inches of bedding, about fifteen centimeters. Deeper is even better.",
)
line(
    "tunnel",
    "2",
    "Down he goes. A turn to the right, a little room at the end, and... there he is!",
    "UNDERGROUND",
)
line("deep", "2", "That's deep bedding.", "UNDERGROUND", "DEEP BEDDING")
chapter()
line("emerge", "12/14", "Night falls. Out he comes!", "NIGHT RUN")
line("pace", "14", "Wild hamsters can run for miles every night.")
line("blocked", "14", "With nowhere to run, he can't get enough exercise.")
line("install", "14/3/4", "Let's put in a wheel.")
line("dash", "14", "Look at him go!")
line("exercise", "14", "That's an exercise wheel.", label="EXERCISE WHEEL")
chapter()
line("spin", "3", "But look between those wires.", "WIRE WHEEL")
line("fall", "3", "His foot slipped right through the gap. That can hurt him.")
line("swap", "3", "Swap those wires for a continuous running surface.")
line(
    "land", "3", "Try that again. Same paws, same pace. Every step lands on something."
)
line("solid", "3", "That's a solid wheel.", label="SOLID WHEEL")
chapter()
line(
    "arch",
    "4",
    "But follow the line of his back. See how it curves up at both ends?",
    "SIDE VIEW",
)
line("strain", "4", "Running bent like that on a small wheel can strain his back.")
line(
    "grow",
    "4",
    "So let's go bigger. For a Syrian, try about twelve inches across, roughly thirty centimeters.",
)
line(
    "straight", "4", "Now watch that same line as he runs. Straight all the way across."
)
line("bigger", "4", "That's a bigger wheel.", "SIDE VIEW", "BIGGER WHEEL")
chapter()
line(
    "shadow",
    "5/12",
    "Morning. Someone walks past the cage. He freezes. Even in the corner, he's out in the open.",
    "DAYTIME",
)
line(
    "shelter",
    "5",
    "Give him places to hide. A wooden house with separate rooms and a cork tunnel.",
)
line(
    "roof",
    "5/12",
    "Lift the roof for a peek. That same shadow goes by. He's fast asleep. Let him sleep during the day.",
    "DAYTIME",
)
line("hide", "5", "That's his hideout.", "DAYTIME", "HIDEOUT")
line(
    "cheeks",
    "☆",
    "By the way, those cheeks are pouches. He packs in food and carries it home.",
)
chapter()
line(
    "grease",
    "6",
    "Next evening, his fur looks a little greasy. Should we give him a wash?",
    "EVENING",
)
line("water", "6", "Stop! Don't wash a hamster in water.")
line(
    "sand",
    "6",
    "Instead, put sand that's safe for hamsters in a shallow dish. Use sand, never dust.",
)
line("roll", "6", "Over he goes. And back again! Look at that fluffy coat!")
line("bath", "6", "That's a sand bath.", label="SAND BATH")
chapter()
line(
    "gnaw",
    "7",
    "And there's that sound again. He's chewing on metal. That's bad for his teeth.",
)
line(
    "teeth",
    "7",
    "His front teeth? They keep growing his entire life, so he needs things to chew.",
    "FRONT TEETH",
)
line("wood", "7", "In go some wooden chews.")
line(
    "bitewood",
    "7",
    "There. Same little jaws, working away at the wood. Hear the difference?",
)
line("toys", "7", "Those are his chew toys.", label="CHEW TOYS")
chapter()
line("perfect", "0", "Perfect.")
line("again", "8/12", "Until tonight. Why is he still chewing the bars?", "NIGHTTIME")
line("friend", "9", "Lonely? How about a friend?")
line(
    "alone",
    "9",
    "Stop. Syrians live alone. Together they can fight and get badly hurt.",
)
line("solo", "9", "One hamster, one home.", label="ONE HAMSTER, ONE HOME")
line("ball", "10", "Playtime outside in an exercise ball?")
line("reject", "10", "Skip it. He can't drink water in there and can get disoriented.")
line(
    "stress",
    "8",
    "Constant bar chewing is often a sign of boredom or stress. A cramped cage can be why.",
)
chapter()
line(
    "over",
    "11",
    "Look down at that tiny pet store cage. See all the space outside it?",
    "FLOOR SPACE",
)
line(
    "measure",
    "11",
    "Many vets and animal charities now recommend at least one hundred by fifty centimeters of unbroken floor space. About forty by twenty inches.",
    "FLOOR SPACE",
)
line("move", "11", "Let's move everything into a roomy glass home.")
line("free", "8/☆", "Now he runs, digs, hauls dinner home. And the bars? Gone.")
line("roam", "11", "That's room to roam.", "NIGHTTIME", "ROOM TO ROAM")
chapter()
line(
    "tonight",
    "2/3/4/5",
    "Still using a small cage? Try these changes tonight.",
    "TONIGHT",
)
line("more", "2", "Add deeper bedding,", label="DEEP BEDDING")
line("wheel", "3/4", "a big wheel with a solid surface,", label="BIG SOLID WHEEL")
line("hut", "5", "and a place to hide.", label="HIDEOUT")
line("soon", "11", "And move him into a bigger home as soon as you can.")
line("loop", "0", "And to think...")
chapter()
DESCRIPTION = "This is a simplified animation. Sizes here are for a Syrian hamster; smaller species need less. If your hamster seems unwell, see a vet who treats small animals."
if __name__ == "__main__":
    print(BREAKS)
    for i, j in zip(BREAKS, BREAKS[1:]):
        print(LINES[i]["scene"], sum(len(words(l["text"])) for l in LINES[i:j]))
    print(sum(len(words(l["text"])) for l in LINES))
