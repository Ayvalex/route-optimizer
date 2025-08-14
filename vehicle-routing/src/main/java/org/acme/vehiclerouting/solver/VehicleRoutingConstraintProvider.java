package org.acme.vehiclerouting.solver;

import ai.timefold.solver.core.api.score.buildin.hardsoftlong.HardSoftLongScore;
import ai.timefold.solver.core.api.score.stream.Constraint;
import ai.timefold.solver.core.api.score.stream.ConstraintFactory;
import ai.timefold.solver.core.api.score.stream.ConstraintProvider;

import org.acme.vehiclerouting.domain.Visit;
import org.acme.vehiclerouting.domain.Vehicle;

public class VehicleRoutingConstraintProvider implements ConstraintProvider {

    public static final String VEHICLE_CAPACITY = "vehicleCapacity";
    public static final String SERVICE_FINISHED_AFTER_MAX_END_TIME = "serviceFinishedAfterMaxEndTime";
    public static final String MINIMIZE_TRAVEL_TIME = "minimizeTravelTime";
    public static final String SERVICE_STARTED_BEFORE_MIN_START_TIME = "serviceStartedBeforeMinStartTime"; //ADDED
    public static final String MINIMIZE_IDLE_TIME = "minimizeIdleTime"; //ADDED
    public static final String DROPOFF_MUST_BE_LAST="dropoffMustBeLast"; //ADDED
    public static final String MINIMIZE_ROUTE_DURATION="minimizeRouteDuration"; //ADDED

    @Override
    public Constraint[] defineConstraints(ConstraintFactory factory) {
        return new Constraint[] {
                vehicleCapacity(factory),
                serviceFinishedAfterMaxEndTime(factory),
                minimizeTravelTime(factory),
                //serviceStartedBeforeMinStartTime(factory), //ADDED
                minimizeIdleTime(factory), //ADDED
                dropoffMustBeLast(factory), //ADDED
                minimizeRouteDuration(factory) //ADDED
        };
    }

    // ************************************************************************
    // Hard constraints
    // ************************************************************************

    protected Constraint vehicleCapacity(ConstraintFactory factory) {
        return factory.forEach(Vehicle.class)
                .filter(vehicle -> vehicle.getTotalDemand() > vehicle.getCapacity())
                .penalizeLong(HardSoftLongScore.ONE_HARD,
                        vehicle -> vehicle.getTotalDemand() - vehicle.getCapacity())
                .asConstraint(VEHICLE_CAPACITY);
    }

    protected Constraint serviceFinishedAfterMaxEndTime(ConstraintFactory factory) {
        return factory.forEach(Visit.class)
                .filter(Visit::isServiceFinishedAfterMaxEndTime)
                .penalizeLong(HardSoftLongScore.ONE_HARD,
                        Visit::getServiceFinishedDelayInMinutes)
                .asConstraint(SERVICE_FINISHED_AFTER_MAX_END_TIME);
    }

    //ADDED
    protected Constraint serviceStartedBeforeMinStartTime(ConstraintFactory factory) {
        return factory.forEach(Visit.class)
            .filter(visit -> visit.getStartServiceTime() != null &&
                             visit.getStartServiceTime().isBefore(visit.getMinStartTime()))
            .penalizeLong(HardSoftLongScore.ONE_HARD,
                          Visit::getServiceStartedTooEarlyInMinutes)
            .asConstraint(SERVICE_STARTED_BEFORE_MIN_START_TIME);
    }

    //ADDED
    protected Constraint dropoffMustBeLast(ConstraintFactory factory) {
        return factory.forEach(Visit.class)
            .filter(visit -> visit.isDropoff() && visit.findNextVisit() != null)
            .penalize(HardSoftLongScore.ONE_HARD)
            .asConstraint(DROPOFF_MUST_BE_LAST);
    }

    // ************************************************************************
    // Soft constraints
    // ************************************************************************

    protected Constraint minimizeTravelTime(ConstraintFactory factory) {
        return factory.forEach(Vehicle.class)
                .penalizeLong(HardSoftLongScore.ONE_SOFT,
                        vehicle -> vehicle.getTotalDrivingTimeSeconds() / 60)
                .asConstraint(MINIMIZE_TRAVEL_TIME);
    }

    //ADDED
    protected Constraint minimizeIdleTime(ConstraintFactory factory) {
        return factory.forEach(Visit.class)
            .filter(visit -> visit.getArrivalTime() != null && visit.getStartServiceTime() != null)
            .penalizeLong(HardSoftLongScore.ofSoft(100),
                Visit::getIdleTimeInRoundedMinutes)
            .asConstraint(MINIMIZE_IDLE_TIME);
    }

    //ADDED
    protected Constraint minimizeRouteDuration(ConstraintFactory factory) {
    return factory.forEach(Vehicle.class)
            .filter(vehicle -> vehicle.getLastVisit() != null)
            .penalizeLong(HardSoftLongScore.ofSoft(200),
                    vehicle -> java.time.Duration.between(
                            vehicle.getRouteStartTime(),
                            vehicle.getRouteEndTime()
                    ).toMinutes())
            .asConstraint(MINIMIZE_ROUTE_DURATION);
    }

}
