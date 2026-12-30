#include <gtest/gtest.h>

#include "arm_driver/motion.hpp"

using arm_driver::Point;

TEST(Reachable, InsideAndOutside)
{
  EXPECT_TRUE(arm_driver::reachable({0.35, 0.10, 0.05}));
  EXPECT_FALSE(arm_driver::reachable({0.80, 0.00, 0.05}));   // too far
  EXPECT_FALSE(arm_driver::reachable({0.35, 0.00, -0.01}));  // into the table
}

TEST(StepToward, NeverLongerThanAllowed)
{
  const Point p = arm_driver::step_toward({0.0, 0.0, 0.0}, {1.0, 0.0, 0.0}, 0.002);
  EXPECT_NEAR(p.x, 0.002, 1e-9);
}

TEST(StepToward, StopsOnTheTarget)
{
  const Point p = arm_driver::step_toward({0.0, 0.0, 0.0}, {0.001, 0.0, 0.0}, 0.002);
  EXPECT_DOUBLE_EQ(p.x, 0.001);
}
