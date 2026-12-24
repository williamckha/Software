#pragma once

#include "software/ai/stp/tactic/tactic_base.hpp"
#include "software/ai/stp/tactic/trajectory_test/trajectory_test_fsm.h"

/**
 * A tactic that makes the assigned robot execute a predetermined circle test trajectory.
 * The trajectory is generated once and then replayed forward without replanning.
 */
class CircleTrajectoryTactic
    : public TacticBase<TrajectoryTestFSM<CircleTrajectoryControlParams>>
{
   public:
    explicit CircleTrajectoryTactic(
        std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr);

    void updateControlParams(const Point& center, double radius,
                             unsigned int num_segments);

    void accept(TacticVisitor& visitor) const override;
};

/**
 * A tactic that makes the assigned robot execute a predetermined square test trajectory.
 */
class SquareTrajectoryTactic
    : public TacticBase<TrajectoryTestFSM<SquareTrajectoryControlParams>>
{
   public:
    explicit SquareTrajectoryTactic(
        std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr);

    void updateControlParams(const Point& center, double side_length);

    void accept(TacticVisitor& visitor) const override;
};

/**
 * A tactic that makes the assigned robot execute a predetermined star test trajectory.
 */
class StarTrajectoryTactic
    : public TacticBase<TrajectoryTestFSM<StarTrajectoryControlParams>>
{
   public:
    explicit StarTrajectoryTactic(
        std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr);

    void updateControlParams(const Point& center, double outer_radius,
                             double inner_radius, unsigned int num_points);

    void accept(TacticVisitor& visitor) const override;
};
