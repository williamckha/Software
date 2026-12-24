#pragma once

#include <optional>

#include "software/ai/navigator/trajectory/test_trajectories.h"
#include "software/ai/stp/tactic/move_primitive.h"
#include "software/ai/stp/tactic/tactic_base.hpp"

/**
 * Control parameters for each test trajectory shape. Each struct owns only the fields
 * relevant to its shape and knows how to generate its own TrajectoryPath.
 */

struct CircleTrajectoryControlParams
{
    Point center{0, 0};
    double radius             = 1.0;
    unsigned int num_segments = 36;

    TrajectoryPath generate(const Point& start, const Vector& start_vel,
                            const KinematicConstraints& constraints) const
    {
        return generateCircle(center, radius, num_segments, start, start_vel,
                              constraints);
    }
};

struct SquareTrajectoryControlParams
{
    Point center{0, 0};
    double side_length = 1.0;

    TrajectoryPath generate(const Point& start, const Vector& start_vel,
                            const KinematicConstraints& constraints) const
    {
        return generateSquare(center, side_length, start, start_vel, constraints);
    }
};

struct StarTrajectoryControlParams
{
    Point center{0, 0};
    double outer_radius     = 1.0;
    double inner_radius     = 0.5;
    unsigned int num_points = 5;

    TrajectoryPath generate(const Point& start, const Vector& start_vel,
                            const KinematicConstraints& constraints) const
    {
        return generateStar(center, outer_radius, inner_radius, num_points, start,
                            start_vel, constraints);
    }
};

/**
 * FSM shared by all trajectory test tactics, parameterized by the shape's control params.
 * It generates the trajectory once (via the control params' generate() method) and then
 * replays it forward on every update, so the robot executes the trajectory without
 * replanning.
 */
template <typename ControlParamsT>
struct TrajectoryTestFSM : TacticFSM<TrajectoryTestFSM<ControlParamsT>>
{
    using ControlParams = ControlParamsT;
    using Update        = TacticFSM<TrajectoryTestFSM<ControlParamsT>>::Update;

    class RunState;

    explicit TrajectoryTestFSM(std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr)
        : TacticFSM<TrajectoryTestFSM<ControlParamsT>>(ai_config_ptr)
    {
    }

    void updateTrajectory(const Update& event);

    /**
     * A trajectory test tactic is never done; the robot keeps replaying the trajectory.
     */
    bool trajectoryDone(const Update& event)
    {
        return false;
    }

    auto operator()()
    {
        using namespace boost::sml;

        DEFINE_SML_STATE(RunState)
        DEFINE_SML_EVENT(Update)
        DEFINE_SML_GUARD(trajectoryDone)
        DEFINE_SML_ACTION(updateTrajectory)

        return make_transition_table(
            *RunState_S + Update_E[!trajectoryDone_G] / updateTrajectory_A = RunState_S,
            RunState_S + Update_E[trajectoryDone_G] / updateTrajectory_A   = X,
            X + Update_E[!trajectoryDone_G] / updateTrajectory_A           = RunState_S,
            X + Update_E / updateTrajectory_A                              = X);
    }

   private:
    // Generated once (on the first update for a robot) and cached so the same trajectory
    // is replayed forward across ticks.
    std::optional<TrajectoryPath> generated_path_;
    Point start_position_;
    Vector start_velocity_;
    uint64_t trajectory_id_ = 0;
};

inline uint64_t nextTrajectoryId()
{
    static uint64_t next_id = 1;
    return next_id++;
}

template <typename ControlParamsT>
void TrajectoryTestFSM<ControlParamsT>::updateTrajectory(const Update& event)
{
    const auto& params = event.control_params;
    const Robot& robot = event.common.robot;

    if (!generated_path_.has_value())
    {
        start_position_ = robot.position();
        start_velocity_ = robot.velocity();

        // Always use the physical-limit trajectory speed for test trajectories.
        const KinematicConstraints constraints(
            robot.robotConstants().robot_trajectory_max_speed_m_per_s,
            robot.robotConstants().robot_trajectory_max_acceleration_m_per_s_2,
            robot.robotConstants().robot_trajectory_max_deceleration_m_per_s_2);

        generated_path_ = params.generate(start_position_, start_velocity_, constraints);

        // A stable identifier for the trajectory, so the primitive executor keeps
        // replaying it across ticks instead of resetting it on every new primitive.
        trajectory_id_ = nextTrajectoryId();
    }

    // Keep the robot's orientation fixed throughout the trajectory.
    event.common.set_primitive(std::make_unique<MovePrimitive>(
        robot, *generated_path_, start_position_, start_velocity_, robot.orientation(),
        TbotsProto::MaxAllowedSpeedMode::PHYSICAL_LIMIT, TbotsProto::DribblerMode::OFF,
        AutoChipOrKick{AutoChipOrKickMode::OFF, 0}, trajectory_id_));
}
