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
    //ADDED
    public static final String SERVICE_STARTED_BEFORE_MIN_START_TIME = "serviceStartedBeforeMinStartTime";
    public static final String MINIMIZE_IDLE_TIME = "minimizeIdleTime";
    //ADDED

    @Override
    public Constraint[] defineConstraints(ConstraintFactory factory) {
        return new Constraint[] {
                vehicleCapacity(factory),
                serviceFinishedAfterMaxEndTime(factory),
                minimizeTravelTime(factory),
                //ADDED
                serviceStartedBeforeMinStartTime(factory),
                minimizeIdleTime(factory)
                //ADDED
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

    // ************************************************************************
    // Soft constraints
    // ************************************************************************

    protected Constraint minimizeTravelTime(ConstraintFactory factory) {
        return factory.forEach(Vehicle.class)
                .penalizeLong(HardSoftLongScore.ONE_SOFT,
                        Vehicle::getTotalDrivingTimeSeconds)
                .asConstraint(MINIMIZE_TRAVEL_TIME);
    }

    //ADDED
    protected Constraint minimizeIdleTime(ConstraintFactory factory) {
        return factory.forEach(Visit.class)
            .filter(visit -> visit.getArrivalTime() != null && visit.getStartServiceTime() != null)
            .penalizeLong(HardSoftLongScore.ofSoft(10),
                Visit::getIdleTimeInRoundedMinutes)
            .asConstraint(MINIMIZE_IDLE_TIME);
    }
    //ADDED
}
