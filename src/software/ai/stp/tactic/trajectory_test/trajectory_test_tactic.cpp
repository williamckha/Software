#include "software/ai/stp/tactic/trajectory_test/trajectory_test_tactic.h"

TrajectoryTestTactic::TrajectoryTestTactic(
    std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr)
    : TacticBase<TrajectoryTestFSM>({RobotCapability::Move}, ai_config_ptr)
{
}

void TrajectoryTestTactic::updateControlParams(
    const TrajectoryTestFSM::ControlParams& control_params)
{
    this->control_params = control_params;
}

void TrajectoryTestTactic::accept(TacticVisitor& visitor) const
{
    visitor.visit(*this);
}
