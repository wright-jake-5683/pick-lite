// A pretend arm: follows /arm/command at a limited speed and reports where its gripper is.
#include <chrono>
#include <memory>

#include "arm_driver/motion.hpp"
#include "geometry_msgs/msg/pose_stamped.hpp"
#include "rclcpp/rclcpp.hpp"
#include "std_srvs/srv/set_bool.hpp"

using geometry_msgs::msg::PoseStamped;
using std_srvs::srv::SetBool;

class Driver : public rclcpp::Node
{
public:
  Driver() : Node("arm_driver")
  {
    rcl_interfaces::msg::ParameterDescriptor limits;
    limits.description = "speed of the gripper in meters per second";
    limits.floating_point_range.resize(1);
    limits.floating_point_range[0].from_value = 0.01;
    limits.floating_point_range[0].to_value = 0.25;
    declare_parameter("max_speed", 0.10, limits);

    pub_ = create_publisher<PoseStamped>("arm/pose", 10);
    sub_ = create_subscription<PoseStamped>(
      "arm/command", 10, [this](const PoseStamped & msg) { on_command(msg); });
    srv_ = create_service<SetBool>(
      "arm/enable",
      [this](const SetBool::Request::SharedPtr req, SetBool::Response::SharedPtr res) {
        enabled_ = req->data;
        if (!enabled_) {
          target_ = now_at_;
        }
        res->success = true;
        res->message = enabled_ ? "arm enabled" : "arm stopped";
        RCLCPP_INFO(get_logger(), "%s", res->message.c_str());
      });
    timer_ = create_wall_timer(std::chrono::milliseconds(20), [this]() { move(); });
    RCLCPP_INFO(get_logger(), "pretend arm ready, disabled until /arm/enable is called");
  }

private:
  void on_command(const PoseStamped & msg)
  {
    const arm_driver::Point p{msg.pose.position.x, msg.pose.position.y, msg.pose.position.z};
    if (!enabled_) {
      return;
    }
    if (!arm_driver::reachable(p)) {
      RCLCPP_WARN_THROTTLE(
        get_logger(), *get_clock(), 2000, "refused: (%.2f, %.2f, %.2f) is out of bounds", p.x, p.y,
        p.z);
      return;
    }
    target_ = p;
  }

  void move()
  {
    now_at_ =
      arm_driver::step_toward(now_at_, target_, get_parameter("max_speed").as_double() * 0.02);
    PoseStamped msg;
    msg.header.stamp = now();
    msg.header.frame_id = "base";
    msg.pose.position.x = now_at_.x;
    msg.pose.position.y = now_at_.y;
    msg.pose.position.z = now_at_.z;
    msg.pose.orientation.x = 1.0;
    msg.pose.orientation.w = 0.0;
    pub_->publish(msg);
  }

  bool enabled_ = false;
  arm_driver::Point now_at_{0.30, 0.0, 0.30}, target_{0.30, 0.0, 0.30};
  rclcpp::Publisher<PoseStamped>::SharedPtr pub_;
  rclcpp::Subscription<PoseStamped>::SharedPtr sub_;
  rclcpp::Service<SetBool>::SharedPtr srv_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Driver>());
  rclcpp::shutdown();
  return 0;
}
