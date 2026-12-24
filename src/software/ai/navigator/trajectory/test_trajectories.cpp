#include "software/ai/navigator/trajectory/test_trajectories.h"

#include <cmath>
#include <vector>

#include "software/ai/navigator/trajectory/bang_bang_trajectory_2d.h"

namespace
{
constexpr double PI = 3.14159265358979323846;

/**
 * Build a TrajectoryPath through the given waypoints. The first bang-bang trajectory
 * starts at start_position with start_velocity and drives to the first waypoint; each
 * subsequent waypoint is reached by appending a new bang-bang trajectory connected at the
 * end of the previous one.
 */
TrajectoryPath buildPath(const std::vector<Point>& waypoints, const Point& start_position,
                         const Vector& start_velocity,
                         const KinematicConstraints& constraints)
{
    auto first_trajectory = std::make_shared<BangBangTrajectory2D>(
        start_position, waypoints.front(), start_velocity, constraints);
    TrajectoryPath path(first_trajectory, BangBangTrajectory2D::generator);
    for (std::size_t i = 1; i < waypoints.size(); ++i)
    {
        // Connect just before the end of the previous segment. TrajectoryPath::append
        // connects at the first node whose end time is >= the connection time, so a tiny
        // epsilon avoids floating-point equality issues when connecting exactly at a
        // node's end time (the connection velocity is still ~0).
        path.append(path.getTotalTime() - 1e-9, waypoints[i], constraints);
    }
    return path;
}

std::vector<Point> sampleCircle(const Point& center, double radius,
                                unsigned int num_segments)
{
    std::vector<Point> waypoints;
    waypoints.reserve(num_segments + 1);
    for (unsigned int i = 0; i < num_segments; ++i)
    {
        const double angle = 2.0 * PI * static_cast<double>(i) / num_segments;
        waypoints.emplace_back(center.x() + radius * std::cos(angle),
                               center.y() + radius * std::sin(angle));
    }
    waypoints.push_back(waypoints.front());
    return waypoints;
}

std::vector<Point> sampleSquare(const Point& center, double side_length)
{
    const double half = side_length / 2.0;
    std::vector<Point> waypoints{
        Point(center.x() - half, center.y() - half),
        Point(center.x() + half, center.y() - half),
        Point(center.x() + half, center.y() + half),
        Point(center.x() - half, center.y() + half),
    };
    waypoints.push_back(waypoints.front());
    return waypoints;
}

std::vector<Point> sampleStar(const Point& center, double outer_radius,
                              double inner_radius, unsigned int num_points)
{
    std::vector<Point> waypoints;
    waypoints.reserve(2 * num_points + 1);
    for (unsigned int i = 0; i < num_points; ++i)
    {
        const double outer_angle = 2.0 * PI * static_cast<double>(i) / num_points;
        const double inner_angle = outer_angle + PI / num_points;
        waypoints.emplace_back(center.x() + outer_radius * std::cos(outer_angle),
                               center.y() + outer_radius * std::sin(outer_angle));
        waypoints.emplace_back(center.x() + inner_radius * std::cos(inner_angle),
                               center.y() + inner_radius * std::sin(inner_angle));
    }
    waypoints.push_back(waypoints.front());
    return waypoints;
}
}  // namespace

TrajectoryPath generateCircle(const Point& center, double radius,
                              unsigned int num_segments, const Point& start_position,
                              const Vector& start_velocity,
                              const KinematicConstraints& constraints)
{
    return buildPath(sampleCircle(center, radius, num_segments), start_position,
                     start_velocity, constraints);
}

TrajectoryPath generateSquare(const Point& center, double side_length,
                              const Point& start_position, const Vector& start_velocity,
                              const KinematicConstraints& constraints)
{
    return buildPath(sampleSquare(center, side_length), start_position, start_velocity,
                     constraints);
}

TrajectoryPath generateStar(const Point& center, double outer_radius, double inner_radius,
                            unsigned int num_points, const Point& start_position,
                            const Vector& start_velocity,
                            const KinematicConstraints& constraints)
{
    return buildPath(sampleStar(center, outer_radius, inner_radius, num_points),
                     start_position, start_velocity, constraints);
}
