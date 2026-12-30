# pick-lite

A small robot application on ROS 2 Jazzy: a pretend camera, a detector, a rule that chooses a part, and a pretend arm.
It belongs to the "Develop, Debug & Deploy" path, and it's the little sister of `pick-and-patrol`.

| | Ubuntu 24.04, or WSL2 on Windows | Mac with an Apple chip |
|---|---|---|
| once | `./setup/ubuntu.sh` | install [Pixi](https://pixi.sh) |
| in each terminal | `source /opt/ros/jazzy/setup.bash` | `pixi shell` |
| build and test | `./setup/check.sh` | `./setup/check.sh` |

    source install/setup.bash        # setup.zsh on a Mac
    ros2 launch bringup pick.launch.py
    ros2 service call /arm/enable std_srvs/srv/SetBool "{data: true}"

With [just](https://just.systems), each job is one word: `just build`, `just test`, `just run`, `just sort`, `just check`.

## The folders

| folder | what's in it | its environment |
|---|---|---|
| `src/` | the ROS packages | ROS: apt or Pixi |
| `setup/` | installation, checks, the test in simulation | |
| `learning/` | trains a detector for the pretend table | `uv sync --extra cpu` |
| `policies/` | 50 demonstrations and a small policy with LeRobot | `uv sync --extra cpu` |
| `harness/` | a language model that looks for faults in recordings | `uv sync` |

A trained detector in the running robot:

    cd learning && uv run --extra cpu python -m pick_learning.train
    uv run --extra cpu python -m pick_learning.export runs/detector/<date>/best.pt
    ros2 launch bringup pick.launch.py model:=$PWD/detector.onnx      # in a terminal with ROS

Looking for a fault in a recording, in a terminal **without** ROS:

    cd harness && uv sync
    ./ros/run.sh cases.py                                   # makes twenty recordings with known faults
    uv run look.py rec-01 --model qwen3:4b                  # local, with Ollama
    ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
    uv run look.py rec-01 --model claude-opus-5-6           # hosted, costs money
    uv run inspect eval evals.py --model none -T helper=rule --epochs 1
