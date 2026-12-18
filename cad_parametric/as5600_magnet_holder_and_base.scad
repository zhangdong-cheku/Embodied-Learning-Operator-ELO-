// ============================================================================
// Embodied_Learning_Operator — AS5600 Radial Magnet Alignment Cap & Gap Gauge
// Ensures concentric mounting of 6x2.5 mm diametric magnet with 1.0 mm air gap
// ============================================================================

$fn = 64;

shaft_d      = 6.0;    // Leader-arm joint shaft diameter (mm)
magnet_d     = 6.0;    // Diametrically magnetized disc OD (mm)
magnet_h     = 2.5;    // Magnet thickness (mm)
clearance    = 0.15;
wall         = 2.2;
hub_h        = 9.0;

module magnet_cap() {
    od = max(shaft_d, magnet_d) + 2 * wall;
    difference() {
        cylinder(h = hub_h + magnet_h + 1.2, d = od);
        // Shaft bore (bottom)
        translate([0, 0, -0.5])
            cylinder(h = hub_h + 0.5, d = shaft_d + clearance);
        // Radial magnet pocket (top)
        translate([0, 0, hub_h + 1.2])
            cylinder(h = magnet_h + 1.0, d = magnet_d + clearance);
        // M3 set-screw side hole
        translate([0, 0, hub_h / 2])
            rotate([0, 90, 0]) cylinder(h = od, d = 2.8);
    }
}

// Print set of 4 caps for the 4-channel ELO leader arm
for (i = [0 : 3]) {
    translate([i * 18, 0, 0]) magnet_cap();
}
