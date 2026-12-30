#pragma once
#include <algorithm>
#include <cmath>

namespace arm_driver
{
struct Point
{
  double x, y, z;
};

// Is the target inside the box that the arm may use? Meters, from the base.
inline bool reachable(const Point & p)
{
  return p.x >= 0.15 && p.x <= 0.55 && std::abs(p.y) <= 0.30 && p.z >= 0.02 && p.z <= 0.50;
}

// One step toward the target, never longer than max_step.
inline Point step_toward(const Point & from, const Point & to, double max_step)
{
  const double dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z;
  const double distance = std::sqrt(dx * dx + dy * dy + dz * dz);
  if (distance <= max_step) {
    return to;
  }
  const double k = max_step / distance;
  return {from.x + k * dx, from.y + k * dy, from.z + k * dz};
}
}  // namespace arm_driver
