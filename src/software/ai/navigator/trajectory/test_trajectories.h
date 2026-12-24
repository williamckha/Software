#pragma once

#include "software/ai/navigator/trajectory/kinematic_constraints.h"
#include "software/ai/navigator/trajectory/trajectory_path.h"
#include "software/geom/point.h"
#include "software/geom/vector.h"

/**
 * Generates the test trajectories used for motion testing/evaluation. Each shape is
 * quantized into a geometric approximation made of connected bang-bang trajectories,
 * so the returned type is always a TrajectoryPath (no new trajectory types are
 * introduced).
 *
 * Every generator begins a trajectory at the given start position and start velocity
 * (typically the robot's current state), drives to the first vertex of the shape, and
 * then traces the shape, closing the loop back to the first vertex.
 */

/**
 * Generate a circular trajectory approximated by a regular polygon.
 *
 * @param center Center of the circle
 * @param radius Radius of the circle
 * @param num_segments Number of straight-line segments used to approximate the circle
 * @param start_position Starting position of the trajectory
 * @param start_velocity Starting velocity of the trajectory
 * @param constraints Kinematic constraints of the trajectory
 *
 * @return A TrajectoryPath tracing the circle
 */
TrajectoryPath generateCircle(const Point& center, double radius,
                              unsigned int num_segments, const Point& start_position,
                              const Vector& start_velocity,
                              const KinematicConstraints& constraints);

/**
 * Generate a square trajectory traced around the given center.
 *
 * @param center Center of the square
 * @param side_length Length of each side of the square
 * @param start_position Starting position of the trajectory
 * @param start_velocity Starting velocity of the trajectory
 * @param constraints Kinematic constraints of the trajectory
 *
 * @return A TrajectoryPath tracing the square
 */
TrajectoryPath generateSquare(const Point& center, double side_length,
                              const Point& start_position, const Vector& start_velocity,
                              const KinematicConstraints& constraints);

/**
 * Generate a star trajectory traced around the given center. The star is a star polygon
 * whose vertices alternate between the outer and inner radius around the circle.
 *
 * @param center Center of the star
 * @param outer_radius Radius of the outer points of the star
 * @param inner_radius Radius of the inner points of the star
 * @param num_points Number of points (spokes) of the star
 * @param start_position Starting position of the trajectory
 * @param start_velocity Starting velocity of the trajectory
 * @param constraints Kinematic constraints of the trajectory
 *
 * @return A TrajectoryPath tracing the star
 */
TrajectoryPath generateStar(const Point& center, double outer_radius, double inner_radius,
                            unsigned int num_points, const Point& start_position,
                            const Vector& start_velocity,
                            const KinematicConstraints& constraints);
