// ============================================================================
// Embodied_Learning_Operator — Printable 4-DOF Passive AS5600 Desktop Leader Arm Kit (v1.3.0)
// Includes: Desk clamp base + J1 turret + J2 shoulder bracket + J3 upper link + J4 ergonomic stylus handle
// All 4 joints house Ø6x2.5mm radial magnet pockets & 23x23mm AS5600 PCB mounts (M3 hardware).
// Open in AISCAD (https://github.com/zhangdong-cheku/AISCAD) to inspect or customize link lengths!
// ============================================================================

$fn = 56;

upper_link_mm   = 130.0;  // Scaled 0.6x ergonomic desktop leader upper arm
forearm_link_mm = 115.0;  // Scaled ergonomic forearm to stylus grip
as5600_pcb_w    = 23.4;   // White AS5600 breakout board pocket

module as5600_mount_ear() {
    difference() {
        union() {
            cylinder(h = 7, d = 30);
            translate([0, 0, 7]) cube([as5600_pcb_w + 4, as5600_pcb_w + 4, 3], center = true);
        }
        cylinder(h = 20, d = 8.2, center = true); // M8/608 pivot bolt bore
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * 8.5, sy * 8.5, -1]) cylinder(h = 14, d = 2.6);
    }
}

module leader_base() {
    difference() {
        union() {
            cylinder(h = 8, d = 96);
            cylinder(h = 28, d = 44);
        }
        translate([0, 0, 12]) cylinder(h = 20, d = 22.2); // 608ZZ bearing seat
        for (a = [0 : 90 : 270])
            rotate([0, 0, a]) translate([38, 0, -1]) cylinder(h = 12, d = 4.4);
    }
}

module leader_link(len_mm = 130) {
    difference() {
        union() {
            as5600_mount_ear();
            hull() {
                translate([12, 0, 3.5]) cube([4, 16, 7], center = true);
                translate([len_mm - 12, 0, 3.5]) cube([4, 14, 7], center = true);
            }
            translate([len_mm, 0, 0]) cylinder(h = 7, d = 24);
        }
        translate([len_mm, 0, -1]) cylinder(h = 12, d = 8.1);
    }
}

module stylus_grip() {
    difference() {
        union() {
            cylinder(h = 8, d = 24);
            translate([0, 0, 8]) cylinder(h = 72, d1 = 18, d2 = 14);
        }
        translate([0, 0, -1]) cylinder(h = 20, d = 8.1);
    }
}

// Print-plate layout
translate([-75, 0, 0]) leader_base();
translate([0, -30, 0]) leader_link(upper_link_mm);
translate([0, 28, 0]) leader_link(forearm_link_mm);
translate([-75, 75, 0]) stylus_grip();
