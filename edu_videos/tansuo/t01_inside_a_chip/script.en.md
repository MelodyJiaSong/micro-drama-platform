# Inside a Chip: Following One Button Press (v10.2, follow-up276)

> Follow one game action inside the same chip. Start with what happens, then explain the words we need.

## s1 What Does a Chip Do in a Game?
### v7_01 Start with a Game
- l01: [凯] What does my phone's processor do while I'm playing a game?
- l02: [林] It works out how the character moves and how the picture changes.
### v7_02 Go Inside
- l03: [凯] What's it like inside?
- l04: [林] Let's go inside and take a look.

## s2 Start with the Tiny Switches
### v7_06 Shrink into the Same Chip
### v7_07 Switches and Connecting Wires
- l10: [林] Now that we've zoomed in, look down. All those tiny things are switches. The wires above connect them.
- l11: [凯] Switches? Do you press them, like a light switch at home?
### v7_09 A Switch You Do Not Press
- l14: [林] You don't press it, and it doesn't move. Electricity controls whether current can pass through it.
- l15: [凯] What about these wires? Why are there more layers above them?

## s3 How the Wires Connect
### v7_10 Look from the Side
- l16: [林] It's clearer from the side. The switches are at the bottom, with fine wires close to them and thicker wires higher up.
- l17: [凯] Can these switches do calculations once they are connected?
### v7_10b Connected to Work Together
- l18: [林] Connect these switches in the right arrangements, and they can work together to do calculations and make decisions. The wires let one result go on to the next calculation.
- l19: [凯] But these wires are at different heights. How does one up here connect to one down there?
### v7_11 Connecting the Levels
- l20: [林] See this little upright post? It joins the wire on this layer to the one above, so electricity can pass between them here.
- l21: [凯] Are those two crossing wires over there connected too?
### v7_14 Crossing Is Not Connecting
- l26: [林] The ones you're pointing at aren't joined. There's material between them that electricity can't pass through. They need a connection like the one we just saw.
- l27: [凯] Oh, I hadn't seen the material between them.
### v7_15 Connecting Farther Places
- l28: [林] Now look at these thicker wires higher up. Some connect places that are far apart, and some carry power to where it's needed.
- l29: [凯] Wait, are there more above us? These aren't all the layers, are they?

## s4 The Same Chip from Above
### v7_16 More Layers Above Us
- l30: [林] Some chips have more than ten metal wiring layers, far more than the few we've looked at.
- l31: [凯] Are there so many layers because there are too many wires to fit on just one?
### v7_17 More Room for the Wires
- l32: [林] Exactly. There are too many wires to fit on one layer, so they're stacked, with wires running at different heights.
- l33: [凯] But when I'm playing a game, how do all these little switches and wires help?
### v7_18 Circuits on the Same Piece of Silicon
- l34: [林] Those switches work together to do the calculations the game needs. We're looking at the phone's processor chip. The different parts you can see are all made on the same piece of silicon, and inside them are those same tiny switches and wires.
- l35: [凯] Wait, are these different parts of one chip, or separate chips in the phone?
### v7_19 Different Jobs Within One Chip
- l36: [林] Right, these are different jobs within this one chip. Some parts can do many kinds of calculations, such as working out how you can move under the game's rules. Others are better at working out the picture, and there are small spaces for keeping information temporarily too.
- l37: [凯] Then let me press forward. Can you show me what happens inside?

## s5 Following One Button Press
### v7_20 Calculating a New Position: An Example
- l38: [林] When you press forward, this part follows the rules written into the game. For example, a wall would stop the character from going through. This time the way is clear, so it can work out the new position after moving forward.
- l39: [凯] Does it use that new position when it works out the picture?
### v7_24 Cache Inside the Chip
- l45: [林] It will. There are small storage spaces inside the chip called caches, and information there can be accessed very quickly. Some information that's needed next can be kept there.
- l46: [凯] Cache? Is that the twelve gigs of RAM listed in my phone's specs?
### v7_21 Cache and the Phone’s RAM Are Different
- l40: [林] No. The RAM listed in the phone's specifications is usually in separate memory chips. This cache is inside the processor chip and holds much less. The part working out the picture uses the character's position to work out where to draw them on the screen.
- l41: [凯] Who decides the game's rules, like where the character can go and how they move?
### v7_25 People Write the Game Rules
- l47: [林] The people who make the game decide those rules. They write them, along with the calculations the game needs, into a program for the chip to follow.
- l48: [凯] So does it always have to calculate the position first, put it in the cache, and then use it to work out the picture?
### v7_27 Not a Fixed Hardware Route
- l51: [林] It doesn't have to go into a cache first every time. We looked at the jobs separately so you could see what each part does. Where the character's position is kept, where it's picked up from, and how the parts work together depend on the program and the chip's design.
- l52: [凯] Then if I leave the game and take a photo, does the chip have different things to work out?

## s6 What Changes for a Photo?
### v7_22 Photos Need Processing Too
- l42: [林] Yes, taking a photo needs different calculations. This area adjusts the picture's colors and brightness, making some details in dark areas clearer.
- l43: [凯] And when it spots a person or a cat in a photo, is it doing the same kind of thing?
### v7_23 Recognizing What Is in a Photo
- l44: [林] Recognizing a person or a cat takes a different kind of calculation. Which parts of the chip work together depends on what you're trying to do.
### v7_30 Back to the Same Chip
- l57: [林] To finish these tasks, the phone also needs parts outside the chip, like RAM and the screen, working together.
- l58: [凯] But the picture moves as soon as I press the button. How does it do all of that so quickly?

## s7 Why Can It Work So Fast?
### v7_31 Some Work Can Happen Together
- l59: [林] Some calculations can happen at the same time. For example, colors in many parts of a picture can be worked out separately, without waiting for one spot to finish before starting the next.
- l60: [凯] Then if the screen is full of people, cars, and buildings, there's even more to work out.
### v7_32 Working Together Within One Chip
- l61: [林] Yes, there's a lot to work out. Different calculations are done separately, then their results come together to turn your button press into that step on the screen.
- l62: [凯] These switches and wires are so tiny. How do people actually make them?

## s8 How Do They Make All This?
### v7_35 Built Layer by Layer
- l66: [林] They're made layer by layer on the same thin piece of material, and each layer has to line up. They aren't tiny separate parts made first and then fitted inside one by one.
- l67: [凯] So many tiny wires, and every layer has to line up… That's a lot harder than I imagined.
### v7_36 Next Time: How It Is Made
- l68: [凯] Next time, can you show me how they're made?
- l69: [林] Sure. Next time, I'll show you how it's made, layer by layer.

