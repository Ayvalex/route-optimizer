package org.acme.vehiclerouting.domain.geo;

import org.acme.vehiclerouting.domain.Location;

import java.util.Collection;
import java.util.HashMap;
import java.util.Map;

public class MatrixDrivingTimeCalculator implements DrivingTimeCalculator {

    private final long[][] timeMatrix;

    public MatrixDrivingTimeCalculator(long[][] timeMatrix) {
        this.timeMatrix = timeMatrix;
    }

    @Override
    public long calculateDrivingTime(Location from, Location to) {
        return timeMatrix[from.getIndex()][to.getIndex()];
    }

    @Override
    public void initDrivingTimeMaps(Collection<Location> locations) {
        for (Location from : locations) {
            Map<Location, Long> drivingTimeMap = new HashMap<>();
            for (Location to : locations) {
                long drivingTime = timeMatrix[from.getIndex()][to.getIndex()];
                drivingTimeMap.put(to, drivingTime);
            }
            from.setDrivingTimeSeconds(drivingTimeMap);
        }
    }
}