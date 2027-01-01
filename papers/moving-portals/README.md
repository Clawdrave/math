# Why the cube flies

### The maths and physics of moving portals

A portal on a piston drops onto a cube that's sitting still. The other portal is fixed to a ramp. Does the cube **plop** out with no speed (A), or **fly** out as fast as the piston came down (B)?

**It flies.** If portals really join two places seamlessly, B is the only answer that leaves you with a cube.

<p align="center"><img src="figures/portals.gif" alt="The same event from two cameras: in the room the piston moves, at the portal the cube moves"></p>

**[Read the full paper (PDF)](moving-portals.pdf)**, with the formulas, proofs and references. Here's the short version.

## The one-minute reason

The piston takes some time to sweep over the cube. So the cube takes that same time to come out of blue, top first.

If the top came out and **stopped**, the next slice would land on it, and the next, and the next. You'd end up with a whole cube squashed into a sheet with no thickness. To stay a cube, the front has to keep clearing out of the way, at exactly the piston's speed.

<p align="center"><img src="figures/shape.svg" width="760" alt="Under A the cube is flattened, under B it stays a cube"></p>

No forces, no energy, no relativity. A cube just has to stay cube-shaped.

## "But a hula hoop doesn't launch anything"

<p align="center"><img src="figures/hoop.svg" width="760" alt="A hoop's two sides move together, a portal pair's do not"></p>

Right, and the same formula says so. What's kept is **speed relative to the portal**:

> speed out = exit portal's speed + (speed in − entrance portal's speed), turned to face out of the exit

A hoop's entrance and exit are the same ring, so they cancel. Here the exit is bolted to the floor, so nothing cancels.

It's also why "motion is relative, so it must be B" is missing a step. The **exit's** motion matters too.

## "But nothing pushed the cube"

True! The cube feels no push from the portal. Treat the portals as the two ends of a wormhole and the energy adds up: the piston's motor has to work harder, and it pays for the flight.

<p align="center"><img src="figures/energy.svg" width="700" alt="The motor pays mv squared, and half of it goes to the cube's flight"></p>

## What if the piston stops halfway?

Then half the cube is moving and half isn't, so it gets a real tug. It leaves at **half** the speed. Stop at 10% and you get 10%. A simulated springy cube agrees.

<p align="center"><img src="figures/stop.svg" width="700" alt="Exit speed grows in step with how much of the cube went through"></p>

## Near the speed of light

It still leaves at the piston's speed. But moving clocks run slow, so the two portals drift apart **in time**, and with enough speed they make a time machine. So "moving portals break physics" has a point. What breaks is cause and effect, not the cube's speed.

<p align="center"><img src="figures/spacetime.svg" width="700" alt="Spacetime diagram with matching clock ticks on the two portals"></p>

## The small print

- This says "**if** portals are seamless, **then** B". It doesn't say portals can exist.
- To get A, you have to crush the cube or teleport it all at once, and then it isn't a portal.
- Gravity is left out while the cube is passing through, and the piston stops instantly. In the animation, gravity switches on once the cube is out.
- None of the physics is new. This puts the argument in one place.

Check the numbers yourself: `python papers/moving-portals/check.py`
