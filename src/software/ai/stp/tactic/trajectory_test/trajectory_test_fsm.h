#pragma once

#include <optional>

#include "software/ai/navigator/trajectory/trajectory_path.h"
#include "software/ai/stp/tactic/tactic_base.hpp"

/**
 * FSM for the TrajectoryTestTactic. It generates a predetermined test trajectory once
 * (on the first update) and then emits a replay move primitive on every update, so the
 * robot executes the trajectory forward without replanning.
 */
struct TrajectoryTestFSM : TacticFSM<TrajectoryTestFSM>
{
    enum class Shape
    {
        CIRCLE,
        SQUARE,
        STAR
    };

    struct ControlParams
    {
        Shape shape = Shape::CIRCLE;
        Point center{0, 0};
        // Circle radius / star outer radius
        double radius = 1.0;
        // Star inner radius
        double inner_radius = 0.5;
        // Square side length
        double side_length = 1.0;
        // Circle segments / star points
        unsigned int num_segments = 36;
        TbotsProto::MaxAllowedSpeedMode max_speed_mode =
            TbotsProto::MaxAllowedSpeedMode::PHYSICAL_LIMIT;
    };

    class RunState;

    using Update = TacticFSM<TrajectoryTestFSM>::Update;

    explicit TrajectoryTestFSM(std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr);

    void updateTrajectory(const Update& event);

    /**
     * Guard for whether the trajectory test is done. A test trajectory tactic is never
     * done (the robot keeps replaying the trajectory), so this always returns false.
     */
    bool trajectoryDone(const Update& event);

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
            X + Update_E[!trajectoryDone_G] / updateTrajectory_A            = RunState_S,
            X + Update_E / updateTrajectory_A                               = X);
    }

   private:
    // Generated once (on the first update for a robot) and cached so the same trajectory
    // is replayed forward across ticks.
    std::optional<TrajectoryPath> generated_path_;
    Point start_position_;
    Vector start_velocity_;
    uint64_t trajectory_id_ = 0;
};
