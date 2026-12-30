# Rules for coding agents

pick-lite is a small ROS 2 Jazzy application: camera, detector, policy, arm. People learn with it.

- Build and test with `./setup/check.sh`. Report what failed; never skip a test to get to green.
- `src/` runs with ROS's Python. `learning/`, `policies/` and `harness/` each have their own environment (`uv sync`). Nothing in `src/` may import from them.
- Code that can be tested without ROS belongs in a file without ROS (`find.py`, `choose.py`, `motion.hpp`).
- Lengths in meters, angles in radians, places in the frame `base`.
- Messages in `pick_interfaces` are a contract. Don't change them without asking.
- Never call `/arm/enable`, and never publish on `/arm/command` by hand. Only a person next to the robot does that.
- `harness/ros/tools.py` stays read-only. No publishers, no service clients in there.
- Keys belong in `.env`, never in code, notebooks or logs.
