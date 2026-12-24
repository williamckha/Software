#include "software/ai/stp/tactic/trajectory_test/trajectory_test_tactic.h"

CircleTrajectoryTactic::CircleTrajectoryTactic(
    std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr)
    : TacticBase<TrajectoryTestFSM<CircleTrajectoryControlParams>>(
          {RobotCapability::Move}, ai_config_ptr)
{
}

void CircleTrajectoryTactic::updateControlParams(const Point& center, double radius,
                                                 unsigned int num_segments)
{
    control_params.center       = center;
    control_params.radius       = radius;
    control_params.num_segments = num_segments;
}

void CircleTrajectoryTactic::accept(TacticVisitor& visitor) const
{
    visitor.visit(*this);
}

SquareTrajectoryTactic::SquareTrajectoryTactic(
    std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr)
    : TacticBase<TrajectoryTestFSM<SquareTrajectoryControlParams>>(
          {RobotCapability::Move}, ai_config_ptr)
{
}

void SquareTrajectoryTactic::updateControlParams(const Point& center, double side_length)
{
    control_params.center      = center;
    control_params.side_length = side_length;
}

void SquareTrajectoryTactic::accept(TacticVisitor& visitor) const
{
    visitor.visit(*this);
}

StarTrajectoryTactic::StarTrajectoryTactic(
    std::shared_ptr<const TbotsProto::AiConfig> ai_config_ptr)
    : TacticBase<TrajectoryTestFSM<StarTrajectoryControlParams>>({RobotCapability::Move},
                                                                 ai_config_ptr)
{
}

void StarTrajectoryTactic::updateControlParams(const Point& center, double outer_radius,
                                               double inner_radius,
                                               unsigned int num_points)
{
    control_params.center       = center;
    control_params.outer_radius = outer_radius;
    control_params.inner_radius = inner_radius;
    control_params.num_points   = num_points;
}

void StarTrajectoryTactic::accept(TacticVisitor& visitor) const
{
    visitor.visit(*this);
}
