#pragma once

#include "software/ai/stp/tactic/tactic_base.hpp"
#include "software/ai/stp/tactic/trajectory_test/trajectory_test_fsm.h"

/**
 * A tactic that makes the assigned robot execute a predetermined test trajectory
 * (circle, square, or star). The trajectory is generated once and then replayed forward
 * without replanning.
 */
class TrajectoryTestTactic : public TacticBase<TrajectoryTestFSM>
{
   public:
    explicit TrajectoryTestTactic(
        std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr);

    void updateControlParams(const TrajectoryTestFSM::ControlParams& control_params);

    void accept(TacticVisitor& visitor) const override;
};
