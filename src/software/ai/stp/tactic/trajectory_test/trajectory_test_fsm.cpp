#include "software/ai/stp/tactic/trajectory_test/trajectory_test_fsm.h"

#include "proto/message_translation/tbots_protobuf.h"
#include "software/ai/navigator/trajectory/test_trajectories.h"
#include "software/ai/stp/tactic/move_primitive.h"

TrajectoryTestFSM::TrajectoryTestFSM(
    std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr)
    : TacticFSM<TrajectoryTestFSM>(ai_config_ptr)
{
}

void TrajectoryTestFSM::updateTrajectory(const Update& event)
{
    const auto& params = event.control_params;
    const Robot& robot = event.common.robot;

    if (!generated_path_.has_value())
    {
        start_position_ = robot.position();
        start_velocity_ = robot.velocity();

        const double max_speed = convertMaxAllowedSpeedModeToMaxAllowedSpeed(
            params.max_speed_mode, robot.robotConstants());
        const KinematicConstraints constraints(
            max_speed, robot.robotConstants().robot_trajectory_max_acceleration_m_per_s_2,
            robot.robotConstants().robot_trajectory_max_deceleration_m_per_s_2);

        switch (params.shape)
        {
            case Shape::CIRCLE:
                generated_path_ =
                    generateCircle(params.center, params.radius, params.num_segments,
                                   start_position_, start_velocity_, constraints);
                break;
            case Shape::SQUARE:
                generated_path_ =
                    generateSquare(params.center, params.side_length, start_position_,
                                   start_velocity_, constraints);
                break;
            case Shape::STAR:
                generated_path_ = generateStar(params.center, params.radius,
                                               params.inner_radius, params.num_segments,
                                               start_position_, start_velocity_,
                                               constraints);
                break;
        }

        // A stable identifier for the trajectory, so the primitive executor keeps
        // replaying it across ticks instead of resetting it on every new primitive.
        static uint64_t next_trajectory_id = 1;
        trajectory_id_                     = next_trajectory_id++;
    }

    // Keep the robot's orientation fixed throughout the trajectory.
    event.common.set_primitive(std::make_unique<MovePrimitive>(
        robot, *generated_path_, start_position_, start_velocity_, robot.orientation(),
        params.max_speed_mode, TbotsProto::DribblerMode::OFF,
        AutoChipOrKick{AutoChipOrKickMode::OFF, 0}, trajectory_id_));
}

bool TrajectoryTestFSM::trajectoryDone(const Update& event)
{
    // A test trajectory tactic is never done; the robot keeps replaying the trajectory.
    return false;
}
