#include "software/ai/navigator/trajectory/test_trajectories.h"

#include <gtest/gtest.h>

#include "software/geom/algorithms/distance.h"

namespace
{
const KinematicConstraints CONSTRAINTS(2.5, 3.0, 2.0);

void expectNear(const Point& actual, const Point& expected, double tolerance = 1e-6)
{
    EXPECT_NEAR(distance(actual, expected), 0.0, tolerance);
}
}  // namespace

TEST(TestTrajectoriesTest, circle_starts_at_start_position_and_closes_loop)
{
    const Point center(0, 0);
    const Point start(0.5, 0.0);

    TrajectoryPath path = generateCircle(center, 1.0, 36, start, Vector(), CONSTRAINTS);

    expectNear(path.getPosition(0.0), start);
    // Closes the loop back at the first vertex (angle 0 => (radius, 0)).
    expectNear(path.getDestination(), Point(1.0, 0.0));
    // Lead-in segment plus one segment per polygon edge.
    EXPECT_EQ(path.getTrajectoryPathNodes().size(), 37u);
}

TEST(TestTrajectoriesTest, square_has_lead_in_and_four_edges)
{
    const Point center(0, 0);
    const Point start(0.0, 0.0);

    TrajectoryPath path = generateSquare(center, 2.0, start, Vector(), CONSTRAINTS);

    expectNear(path.getPosition(0.0), start);
    // Returns to the first corner (bottom-left).
    expectNear(path.getDestination(), Point(-1.0, -1.0));
    EXPECT_EQ(path.getTrajectoryPathNodes().size(), 5u);
}

TEST(TestTrajectoriesTest, star_closes_loop_at_first_outer_vertex)
{
    const Point center(0, 0);
    const Point start(1.0, 0.0);

    TrajectoryPath path =
        generateStar(center, 1.0, 0.5, 5, start, Vector(), CONSTRAINTS);

    expectNear(path.getPosition(0.0), start);
    // Returns to the first outer vertex (angle 0 => (outer_radius, 0)).
    expectNear(path.getDestination(), Point(1.0, 0.0));
    // Lead-in plus 2 * num_points edges.
    EXPECT_EQ(path.getTrajectoryPathNodes().size(), 11u);
}
