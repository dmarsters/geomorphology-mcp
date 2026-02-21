"""
Geomorphology MCP Server

Three-layer architecture for zero-cost landform aesthetic composition:
- Layer 1: Pure taxonomy (landform processes, terrain types, erosion agents, depositional features)
- Layer 2: Deterministic mapping (intent → parameters, terrain vocabulary)
- Layer 3: Claude synthesis interface

Phase 2.6: Rhythmic presets with 5 curated oscillation patterns
    - erosion_cycle (16):         river_valley ↔ glacial_cirque (water ↔ ice carving)
    - tectonic_pulse (30):        alluvial_plain ↔ volcanic_cone (deposition ↔ uplift, LCM hub)
    - coastal_breathing (18):     sea_cliff ↔ barrier_beach (erosion ↔ deposition)
    - weathering_drift (22):      karst_tower ↔ desert_mesa (dissolution ↔ mechanical)
    - aeolian_pendulum (24):      sand_dune ↔ loess_plateau (wind transport ↔ wind deposit)

Phase 2.7: Attractor visualization prompt generation
    - 7 discovered/curated attractor presets from Tier 4D analysis

Decomposition (inverse pipeline):
    - decompose_geomorph_from_description: text → 5D coordinates (Layer 2, 0 tokens)
    - validate_geomorph_decomposition: round-trip fidelity test
    - Algorithm: keyword matching against 6 visual types → softmax blend → coordinates
    - Completes round-trip: coordinates → prompt → image → description → coordinates

Complements Powers of Ten at the geographic-to-continental scale range.
Complements Patina & Weathering by operating at landscape scale rather
than material/object scale — same erosion physics, different orders
of magnitude.

Based on physical geography, fluvial geomorphology, glaciology,
coastal processes, volcanology, and structural geology.
"""

from fastmcp import FastMCP
import json
import math
import re
from typing import Dict, List, Any, Optional

mcp = FastMCP("Geomorphology")


# ============================================================================
# LAYER 1: GEOMORPHOLOGY TAXONOMY (0 TOKENS)
# ============================================================================

LANDFORM_PROCESSES = {
    "fluvial": {
        "name": "Fluvial (River)",
        "agent": "running water",
        "description": "Rivers carving valleys, transporting sediment, building deltas. The dominant landscape sculptor on Earth.",
        "erosion_features": ["V-shaped valley", "gorge", "waterfall", "rapids", "meander cutbank", "pothole"],
        "depositional_features": ["alluvial fan", "floodplain", "delta", "point bar", "oxbow lake", "levee"],
        "time_scale": "thousands to millions of years",
        "visual_character": "dendritic branching patterns, sinuous curves, terraced levels"
    },
    "glacial": {
        "name": "Glacial (Ice)",
        "agent": "moving ice",
        "description": "Glaciers grinding valleys wide and deep, depositing moraines and erratics. The sculptor of alpine and polar landscapes.",
        "erosion_features": ["U-shaped valley", "cirque", "arête", "horn peak", "hanging valley", "fjord"],
        "depositional_features": ["moraine", "drumlin", "esker", "erratic boulder", "outwash plain", "kettle lake"],
        "time_scale": "thousands to hundreds of thousands of years",
        "visual_character": "smooth scoured surfaces, sharp ridgelines, broad valleys, striated rock"
    },
    "coastal": {
        "name": "Coastal (Wave & Tide)",
        "agent": "ocean waves, tides, currents",
        "description": "Waves attacking cliffs, longshore drift building spits and bars. The dynamic boundary between land and sea.",
        "erosion_features": ["sea cliff", "wave-cut platform", "sea arch", "sea stack", "blowhole", "cave"],
        "depositional_features": ["beach", "spit", "tombolo", "barrier island", "lagoon", "salt marsh"],
        "time_scale": "years to thousands of years",
        "visual_character": "linear forms parallel to coast, dramatic vertical cliffs, smooth wave-worked surfaces"
    },
    "aeolian": {
        "name": "Aeolian (Wind)",
        "agent": "wind",
        "description": "Wind sculpting desert landforms, building dune fields, polishing rock surfaces. The artist of arid landscapes.",
        "erosion_features": ["yardang", "ventifact", "desert pavement", "deflation hollow", "rock pedestal", "natural arch"],
        "depositional_features": ["barchan dune", "star dune", "longitudinal dune", "loess plateau", "sand sheet", "erg"],
        "time_scale": "years to millions of years",
        "visual_character": "flowing curves, wind-aligned forms, polished surfaces, ripple patterns"
    },
    "volcanic": {
        "name": "Volcanic (Magmatic)",
        "agent": "magma, lava, pyroclastic material",
        "description": "Volcanoes building new land from below — cones, flows, calderas. Constructive geology at its most dramatic.",
        "erosion_features": ["caldera", "explosion crater", "lahar channel", "volcanic neck"],
        "depositional_features": ["shield volcano", "stratovolcano", "cinder cone", "lava flow", "lava tube", "tephra field"],
        "time_scale": "hours to millions of years",
        "visual_character": "conical symmetry, radial drainage, dark basalt against vegetation, steam and gas"
    },
    "tectonic": {
        "name": "Tectonic (Crustal)",
        "agent": "plate movement, faulting, folding",
        "description": "Crustal forces uplifting mountain ranges, creating rift valleys, folding strata. The deep structural backbone of landscape.",
        "erosion_features": ["fault scarp", "rift valley", "graben", "horst"],
        "depositional_features": ["fold mountain", "thrust sheet", "accretionary wedge", "foreland basin"],
        "time_scale": "millions to hundreds of millions of years",
        "visual_character": "linear fault traces, tilted strata, asymmetric ridges, massive uplift"
    },
    "karst": {
        "name": "Karst (Dissolution)",
        "agent": "chemical dissolution (carbonic acid on limestone/dolomite)",
        "description": "Water dissolving soluble rock creating caves, sinkholes, tower landscapes. Hidden underground architecture.",
        "erosion_features": ["sinkhole", "doline", "polje", "karst tower", "cockpit karst", "cenote"],
        "depositional_features": ["stalactite", "stalagmite", "flowstone", "travertine terrace", "tufa", "cave pearl"],
        "time_scale": "thousands to millions of years",
        "visual_character": "dramatic vertical relief, pocked surfaces, underground voids, tower forests"
    },
    "mass_wasting": {
        "name": "Mass Wasting (Gravity)",
        "agent": "gravity acting on unstable slopes",
        "description": "Landslides, rockfalls, creep — gravity pulling material downslope. The sudden and the gradual reshaping of hillsides.",
        "erosion_features": ["landslide scar", "scree slope", "slump block", "debris flow channel"],
        "depositional_features": ["talus cone", "debris fan", "hummocky terrain", "landslide dam", "solifluction lobe"],
        "time_scale": "seconds (rockfall) to millennia (creep)",
        "visual_character": "chaotic jumbled terrain, angular debris, exposed fresh rock, tilted trees"
    },
}


TERRAIN_TYPES = {
    "river_valley": {
        "name": "River Valley",
        "process": "fluvial",
        "description": "V-shaped or broad valley carved by running water with floodplain, terraces, and meandering channel",
        "visual_markers": ["sinuous river channel reflecting sky", "terraced valley sides showing former flood levels", "riparian vegetation lining banks", "gravel bars exposed at low water", "floodplain agriculture in flat valley floor"],
        "color_palette": ["water blue-green", "gravel grey", "vegetation green", "alluvial brown", "terrace ochre"],
        "structural_character": "linear sinuous, nested terraces, dendritic tributary pattern"
    },
    "glacial_cirque": {
        "name": "Glacial Cirque / Alpine",
        "process": "glacial",
        "description": "Amphitheatre-shaped basin carved by glacier with arête ridges, horn peaks, and tarn lakes",
        "visual_markers": ["semicircular headwall of bare rock curving around basin", "arête knife-edge ridge between adjacent cirques", "tarn lake pooled in scooped basin floor", "horn peak where three or more cirques converge", "moraine ridge marking glacier's former extent"],
        "color_palette": ["rock grey", "tarn blue", "snow white", "scree brown", "alpine meadow green"],
        "structural_character": "amphitheatre curves, knife-edge ridges, pyramidal peaks"
    },
    "volcanic_cone": {
        "name": "Volcanic Cone / Stratovolcano",
        "process": "volcanic",
        "description": "Symmetrical cone built by alternating lava flows and pyroclastic layers with radial drainage and crater summit",
        "visual_markers": ["near-perfect conical symmetry tapering to crater summit", "radial gully system draining all sides equally", "lava flow lobes darker than surrounding tephra", "fumarole steam venting from crater or flank", "treeline boundary where vegetation surrenders to volcanic substrate"],
        "color_palette": ["basalt black", "tephra grey", "snow cap white", "fumarole yellow", "forest green lower slopes"],
        "structural_character": "conical symmetry, radial drainage, layered construction"
    },
    "sea_cliff": {
        "name": "Sea Cliff / Coastal Erosion",
        "process": "coastal",
        "description": "Vertical or near-vertical rock face attacked by waves with cave, arch, and stack formations",
        "visual_markers": ["vertical rock face meeting horizontal wave-cut platform", "sea cave penetrating cliff base at wave attack zone", "sea arch spanning between cliff and detached stack", "isolated sea stack standing as remnant of former cliff line", "white wave spray against dark cliff face"],
        "color_palette": ["cliff rock colour", "white wave spray", "ocean blue-green", "platform grey", "seabird white"],
        "structural_character": "vertical planes meeting horizontal surfaces, progressive retreat"
    },
    "sand_dune": {
        "name": "Sand Dune Field",
        "process": "aeolian",
        "description": "Wind-sculpted sand formations with slip faces, ripple patterns, and flowing curves",
        "visual_markers": ["sharp crest line between windward and lee slopes", "avalanche face at angle of repose on lee side", "wind ripple pattern covering windward surface", "interdune flat or corridor between dune forms", "shadow play across dune curves at low sun angle"],
        "color_palette": ["sand gold", "shadow purple", "crest bright", "interdune darker", "sky deep blue"],
        "structural_character": "flowing curves, sharp crests, asymmetric profiles, wind-aligned patterns"
    },
    "karst_tower": {
        "name": "Karst Tower / Tropical Karst",
        "process": "karst",
        "description": "Dramatic vertical limestone towers rising from flat plains, dissolved and sculpted by tropical rainfall",
        "visual_markers": ["near-vertical tower walls rising from flat paddy fields", "solution fluting creating vertical groove patterns on rock faces", "cave openings dark against pale limestone", "tropical vegetation clinging to tower flanks and summits", "mist threading between tower bases at dawn"],
        "color_palette": ["limestone pale grey", "vegetation deep green", "paddy water silver", "cave shadow black", "mist white"],
        "structural_character": "extreme vertical relief, clustered towers, flat intervening plains"
    },
    "alluvial_plain": {
        "name": "Alluvial Plain / Delta",
        "process": "fluvial",
        "description": "Flat depositional landscape built by river sediment with distributary channels and fertile soil",
        "visual_markers": ["braided or distributary channel network spreading across flat surface", "levee ridges slightly elevated above surrounding floodplain", "oxbow lakes marking former channel positions", "agricultural patchwork exploiting rich alluvial soil", "horizon-to-horizon flatness with minimal topographic relief"],
        "color_palette": ["alluvial brown", "crop green", "water channel blue", "paddy gold", "horizon haze"],
        "structural_character": "extreme horizontal, distributary branching, minimal relief"
    },
    "desert_mesa": {
        "name": "Desert Mesa / Butte",
        "process": "aeolian + mass_wasting",
        "description": "Flat-topped remnant plateau capped by resistant rock layer with vertical cliff faces and talus aprons",
        "visual_markers": ["flat caprock surface truncating horizontal strata", "vertical cliff band of resistant rock layer", "talus apron of angular debris at cliff base", "horizontal colour banding showing stratigraphic layers", "isolation — remnant mesa standing alone in eroded plain"],
        "color_palette": ["sandstone red-orange", "caprock dark", "talus brown", "desert floor tan", "deep blue sky"],
        "structural_character": "horizontal layers, vertical faces, flat tops, isolated remnants"
    },
    "barrier_beach": {
        "name": "Barrier Beach / Spit",
        "process": "coastal",
        "description": "Long narrow sand or shingle ridge built by longshore drift, protecting lagoon behind",
        "visual_markers": ["long narrow sand ridge extending parallel to mainland coast", "lagoon or estuary sheltered behind barrier", "wave wash zone with swash marks and shell debris", "recurved tip where spit changes direction at distal end", "dune vegetation stabilizing crest of barrier"],
        "color_palette": ["sand pale", "ocean blue", "lagoon green", "dune grass yellow-green", "shell white"],
        "structural_character": "linear, narrow, parallel to coast, sheltering enclosed water"
    },
    "loess_plateau": {
        "name": "Loess Plateau / Wind Deposit",
        "process": "aeolian",
        "description": "Thick wind-deposited silt blanket deeply incised by gullying, creating dramatic badland terrain",
        "visual_markers": ["vertical loess cliff faces showing uniform fine-grained deposit", "deeply incised gully network cutting through soft material", "cave dwellings carved into vertical loess faces", "flat plateau remnants between dissected gully systems", "distinctive buff-yellow colour of wind-deposited silt"],
        "color_palette": ["loess buff-yellow", "gully shadow dark", "plateau flat ochre", "sparse green", "sky blue contrast"],
        "structural_character": "deeply dissected, vertical faces in soft material, gully networks"
    },
}


# Erosion intensity classification
EROSION_INTENSITY = {
    "pristine": {"description": "Minimal erosion — fresh geological surface", "age_indicator": "recently formed", "visual_quality": "sharp edges, unweathered surfaces, original form preserved"},
    "youthful": {"description": "Early stage erosion beginning to modify form", "age_indicator": "thousands of years", "visual_quality": "incising, V-shaped valleys, steep gradients, active downcutting"},
    "mature": {"description": "Balanced erosion and deposition, maximum relief", "age_indicator": "tens of thousands to millions of years", "visual_quality": "broad valleys, graded profiles, diverse landforms, maximum landscape complexity"},
    "old_age": {"description": "Erosion dominant, relief reducing toward peneplain", "age_indicator": "millions to tens of millions of years", "visual_quality": "gentle slopes, wide floodplains, residual hills (monadnocks), approaching base level"},
    "peneplain": {"description": "Near-complete erosion to base level — almost flat", "age_indicator": "tens of millions of years", "visual_quality": "minimal relief, gentle undulation, rare inselberg standing above plain"},
}


# ============================================================================
# 5D Parameter Space
# ============================================================================

GEOMORPH_PARAMETER_NAMES = [
    "relief_intensity",     # 0 = flat peneplain → 1 = extreme vertical relief
    "erosion_maturity",     # 0 = pristine/fresh → 1 = deeply weathered/old age
    "process_energy",       # 0 = passive/dormant → 1 = actively eroding/depositing
    "structural_order",     # 0 = chaotic/mass wasting → 1 = highly ordered/geometric
    "water_presence",       # 0 = arid/dry → 1 = saturated/submerged
]

GEOMORPH_PARAMETER_BOUNDS = [0.0, 1.0]
GEOMORPH_DIMENSIONALITY = 5


# ============================================================================
# 10 Canonical States
# ============================================================================

GEOMORPH_CANONICAL_STATES: Dict[str, Dict[str, float]] = {
    "river_valley": {
        "relief_intensity": 0.55, "erosion_maturity": 0.50, "process_energy": 0.65,
        "structural_order": 0.60, "water_presence": 0.80,
    },
    "glacial_cirque": {
        "relief_intensity": 0.85, "erosion_maturity": 0.40, "process_energy": 0.50,
        "structural_order": 0.70, "water_presence": 0.55,
    },
    "volcanic_cone": {
        "relief_intensity": 0.90, "erosion_maturity": 0.15, "process_energy": 0.85,
        "structural_order": 0.85, "water_presence": 0.20,
    },
    "sea_cliff": {
        "relief_intensity": 0.75, "erosion_maturity": 0.45, "process_energy": 0.80,
        "structural_order": 0.55, "water_presence": 0.90,
    },
    "sand_dune": {
        "relief_intensity": 0.40, "erosion_maturity": 0.30, "process_energy": 0.60,
        "structural_order": 0.75, "water_presence": 0.05,
    },
    "karst_tower": {
        "relief_intensity": 0.95, "erosion_maturity": 0.70, "process_energy": 0.40,
        "structural_order": 0.50, "water_presence": 0.65,
    },
    "alluvial_plain": {
        "relief_intensity": 0.05, "erosion_maturity": 0.60, "process_energy": 0.45,
        "structural_order": 0.65, "water_presence": 0.75,
    },
    "desert_mesa": {
        "relief_intensity": 0.70, "erosion_maturity": 0.65, "process_energy": 0.30,
        "structural_order": 0.80, "water_presence": 0.08,
    },
    "barrier_beach": {
        "relief_intensity": 0.10, "erosion_maturity": 0.25, "process_energy": 0.70,
        "structural_order": 0.60, "water_presence": 0.85,
    },
    "loess_plateau": {
        "relief_intensity": 0.60, "erosion_maturity": 0.55, "process_energy": 0.50,
        "structural_order": 0.40, "water_presence": 0.15,
    },
}


# ============================================================================
# 6 Visual Types
# ============================================================================

GEOMORPH_VISUAL_TYPES = {
    "sculptured_vertical": {
        "center": {
            "relief_intensity": 0.88, "erosion_maturity": 0.35, "process_energy": 0.65,
            "structural_order": 0.72, "water_presence": 0.40,
        },
        "keywords": [
            "extreme vertical relief — cliff faces, tower walls, cone flanks",
            "exposed rock strata showing geological time in colour bands",
            "sharp ridgelines and arêtes dividing adjacent drainage basins",
            "shadow play across vertical surfaces at raking sun angles",
            "snow or ice capping highest elevations above treeline",
        ],
        "optical": {"finish": "rock_matte", "scatter": "atmospheric_haze", "transparency": "clear_mountain_air"},
        "color_associations": ["rock grey", "strata colour bands", "snow white", "shadow blue-purple", "alpine sky"],
    },
    "flowing_depositional": {
        "center": {
            "relief_intensity": 0.12, "erosion_maturity": 0.50, "process_energy": 0.55,
            "structural_order": 0.62, "water_presence": 0.78,
        },
        "keywords": [
            "flat or gently undulating depositional surface extending to horizon",
            "distributary channel network spreading across alluvial plain",
            "agricultural patchwork exploiting fertile deposited sediment",
            "levee ridges and oxbow lakes recording former channel positions",
            "atmospheric perspective creating depth across minimal relief",
        ],
        "optical": {"finish": "sediment_soft", "scatter": "haze_distance", "transparency": "water_reflective"},
        "color_associations": ["alluvial brown", "crop green-gold", "water silver-blue", "horizon haze", "sky dome"],
    },
    "wave_carved": {
        "center": {
            "relief_intensity": 0.50, "erosion_maturity": 0.38, "process_energy": 0.75,
            "structural_order": 0.58, "water_presence": 0.88,
        },
        "keywords": [
            "sea cliff vertical face meeting horizontal wave-cut platform",
            "white wave spray exploding against dark rock face",
            "sea stacks standing as isolated remnants of former cliff",
            "longshore drift building sand or shingle spits and bars",
            "tidal zone banding — splash, intertidal, subtidal colour change",
        ],
        "optical": {"finish": "wet_rock_gloss", "scatter": "sea_spray", "transparency": "ocean_depth"},
        "color_associations": ["cliff rock", "ocean blue-green", "wave white", "platform grey", "tidal zone bands"],
    },
    "wind_sculpted": {
        "center": {
            "relief_intensity": 0.52, "erosion_maturity": 0.48, "process_energy": 0.48,
            "structural_order": 0.68, "water_presence": 0.08,
        },
        "keywords": [
            "sand dune crests sharp against deep blue desert sky",
            "wind ripple patterns covering surfaces at every observable scale",
            "mesa caprock horizontal against surrounding eroded terrain",
            "ventifact polish on exposed rock faces — wind-abraded smooth",
            "extreme colour saturation from dry atmosphere and low humidity",
        ],
        "optical": {"finish": "sand_warm_matte", "scatter": "clear_desert_air", "transparency": "dust_veil"},
        "color_associations": ["sand gold", "sandstone red", "sky deep blue", "shadow purple", "caprock dark"],
    },
    "dissolved_karst": {
        "center": {
            "relief_intensity": 0.80, "erosion_maturity": 0.68, "process_energy": 0.38,
            "structural_order": 0.48, "water_presence": 0.62,
        },
        "keywords": [
            "limestone towers rising vertically from flat flooded plain",
            "solution fluting creating vertical groove patterns on rock faces",
            "cave entrance dark void penetrating into underground network",
            "stalactite and stalagmite formations in cathedral-scale caverns",
            "tropical vegetation clinging to vertical karst surfaces",
        ],
        "optical": {"finish": "limestone_pale", "scatter": "mist_layer", "transparency": "cave_dark_void"},
        "color_associations": ["limestone pale grey", "cave black", "vegetation green", "mist white", "water turquoise"],
    },
    "chaotic_collapse": {
        "center": {
            "relief_intensity": 0.65, "erosion_maturity": 0.58, "process_energy": 0.70,
            "structural_order": 0.25, "water_presence": 0.30,
        },
        "keywords": [
            "jumbled angular debris covering slope in chaotic arrangement",
            "landslide scar exposing fresh rock contrasting weathered surface",
            "tilted trees and disrupted soil indicating active slope movement",
            "hummocky terrain with irregular mounds and depressions",
            "exposed stratigraphic layers rotated and displaced by failure",
        ],
        "optical": {"finish": "rough_angular", "scatter": "dust_cloud", "transparency": "debris_opacity"},
        "color_associations": ["fresh rock light", "weathered surface dark", "soil brown", "displaced green", "scar grey"],
    },
}


# ============================================================================
# Visual Vocabulary
# ============================================================================

GEOMORPH_VISUAL_VOCABULARY = {
    "relief_character": [
        "flat peneplain — horizon-to-horizon minimal relief",
        "gently undulating — low hills, subtle elevation change",
        "moderate relief — distinct valleys and ridges",
        "strong relief — deep valleys, prominent ridges and peaks",
        "dramatic relief — cliff faces, vertical walls, knife-edge ridges",
        "extreme relief — towering vertical landforms, abyssal gorges",
    ],
    "erosion_stage": [
        "pristine — fresh geological surface, sharp unweathered edges",
        "youthful — active incision, V-shaped valleys, steep gradients",
        "mature — balanced erosion and deposition, diverse landforms",
        "old age — broad valleys, gentle slopes, approaching base level",
        "peneplain — near-complete erosion, residual monadnocks only",
    ],
    "process_signature": [
        "dormant — no active geological process visible",
        "slow passive — weathering and creep only",
        "moderate — seasonal erosion and deposition cycles",
        "active — visible ongoing transport and reshaping",
        "vigorous — rapid erosion, active volcanism, storm waves attacking",
        "catastrophic — sudden mass failure, eruption, flood in progress",
    ],
    "structural_pattern": [
        "chaotic — random debris, no discernible order",
        "irregular — some pattern but disrupted and inconsistent",
        "semi-ordered — recognizable pattern with local variation",
        "ordered — clear geometric or branching pattern",
        "highly ordered — strong symmetry, parallel ridges, radial drainage",
        "geometric — near-perfect symmetry (volcanic cone, dune crest, crystal cave)",
    ],
    "water_relationship": [
        "arid — no visible water, dry surfaces, desiccation cracks",
        "ephemeral — dry channels showing evidence of past flow",
        "seasonal — intermittent water presence, green riparian strips",
        "perennial — permanent streams, lakes, saturated ground",
        "dominant water — coastline, flood, submerged platforms",
        "subaqueous — underwater terrain, reef, submarine canyon",
    ],
    "light_terrain": [
        "flat light — even illumination across minimal relief",
        "raking light — low sun angle revealing subtle surface texture",
        "dramatic shadow — strong shadows defining vertical relief",
        "atmospheric depth — haze layers creating distance perception",
        "underwater caustics — light patterns refracted through water surface",
    ],
}


# ============================================================================
# Phase 2.6 Rhythmic Presets
# ============================================================================

GEOMORPH_RHYTHMIC_PRESETS = {
    "erosion_cycle": {
        "period": 16,
        "state_a": "river_valley",
        "state_b": "glacial_cirque",
        "pattern": "sinusoidal",
        "description": (
            "Fluvial V-valley morphing into glacial U-valley — "
            "the two great landscape sculptors alternating. "
            "Shared period 16 with patina/grading/botanical/scale."
        ),
    },
    "coastal_breathing": {
        "period": 18,
        "state_a": "sea_cliff",
        "state_b": "barrier_beach",
        "pattern": "sinusoidal",
        "description": (
            "Coastal erosion (cliff) oscillating with coastal deposition (beach) — "
            "the wave-driven cycle of destruction and construction. "
            "Shared period 18 with nuclear/splash/patina/grading/botanical/scale."
        ),
    },
    "weathering_drift": {
        "period": 22,
        "state_a": "karst_tower",
        "state_b": "desert_mesa",
        "pattern": "sinusoidal",
        "description": (
            "Chemical dissolution (karst) versus mechanical weathering (mesa) — "
            "the two weathering endpoints in contrasting climates. "
            "Shared period 22 with catastrophe/heraldic/splash/grading/botanical/scale."
        ),
    },
    "aeolian_pendulum": {
        "period": 24,
        "state_a": "sand_dune",
        "state_b": "loess_plateau",
        "pattern": "sinusoidal",
        "description": (
            "Wind transport (dune) versus wind deposit (loess) — "
            "the aeolian process arc from mobile to fixed. "
            "Shared period 24 with patina/grading/botanical/scale."
        ),
    },
    "tectonic_pulse": {
        "period": 30,
        "state_a": "alluvial_plain",
        "state_b": "volcanic_cone",
        "pattern": "sinusoidal",
        "description": (
            "Flat deposition versus explosive uplift — the full "
            "constructive-destructive arc of geological process. "
            "MAJOR LCM HUB period 30 for full-system synchronization."
        ),
    },
}


# ============================================================================
# Phase 2.7 Attractor Presets
# ============================================================================

GEOMORPH_ATTRACTOR_PRESETS = {
    "period_30": {
        "name": "Period 30 — Universal Sync",
        "description": (
            "Dominant LCM synchronization. Geomorphic state is a mature "
            "fluvial landscape — river valley with moderate relief, balanced "
            "erosion and deposition, perennial water. The most common and "
            "stable landscape type on Earth's surface."
        ),
        "basin_size": 0.116, "classification": "lcm_sync",
        "source_domains": ["microscopy", "diatom", "heraldic", "surface_design", "splash", "patina", "grading", "botanical", "scale", "geomorph"],
        "state": {
            "relief_intensity": 0.50, "erosion_maturity": 0.50, "process_energy": 0.55,
            "structural_order": 0.60, "water_presence": 0.70,
        },
    },
    "period_29": {
        "name": "Period 29 — Emergent Resonance",
        "description": (
            "Emergent multi-domain attractor. Geomorphic character is a "
            "coastal-fluvial transition — river meeting sea, estuary dynamics, "
            "where fluvial and coastal processes interact. Emergent complexity "
            "from process interaction."
        ),
        "basin_size": 0.084, "classification": "lcm_sync",
        "source_domains": ["microscopy", "nuclear", "catastrophe", "diatom", "heraldic"],
        "state": {
            "relief_intensity": 0.35, "erosion_maturity": 0.45, "process_energy": 0.65,
            "structural_order": 0.55, "water_presence": 0.82,
        },
    },
    "period_19": {
        "name": "Period 19 — Gap Flow",
        "description": (
            "Novel gap-filler. Geomorphic state is the glacial-periglacial "
            "boundary — where ice meets unfrozen ground, freeze-thaw dominates, "
            "and patterned ground forms. The edge of glaciation."
        ),
        "basin_size": 0.074, "classification": "novel",
        "source_domains": ["microscopy", "nuclear", "catastrophe", "diatom"],
        "state": {
            "relief_intensity": 0.65, "erosion_maturity": 0.35, "process_energy": 0.55,
            "structural_order": 0.58, "water_presence": 0.50,
        },
    },
    "period_28": {
        "name": "Period 28 — Composite Beat",
        "description": (
            "Novel composite. Geomorphic tension between volcanic construction "
            "and erosive destruction — a young volcanic landscape where rivers "
            "are already cutting into fresh lava flows. Creation and destruction "
            "simultaneous."
        ),
        "basin_size": 0.024, "classification": "novel",
        "source_domains": ["microscopy", "nuclear", "catastrophe", "diatom"],
        "state": {
            "relief_intensity": 0.78, "erosion_maturity": 0.25, "process_energy": 0.75,
            "structural_order": 0.65, "water_presence": 0.35,
        },
    },
    "period_60": {
        "name": "Period 60 — Harmonic Hub",
        "description": (
            "Major LCM hub. Full geomorphic repertoire in long cycle — "
            "every terrain type and process gets representation."
        ),
        "basin_size": 0.040, "classification": "harmonic",
        "source_domains": ["microscopy", "nuclear", "catastrophe", "diatom"],
        "state": {
            "relief_intensity": 0.55, "erosion_maturity": 0.48, "process_energy": 0.52,
            "structural_order": 0.55, "water_presence": 0.48,
        },
    },
    "bifurcation_edge": {
        "name": "Bifurcation Edge — Erosion/Deposition Threshold",
        "description": (
            "Curated state at the exact threshold between net erosion "
            "and net deposition — the graded profile where a river "
            "neither cuts nor fills. Maximum geomorphic equilibrium."
        ),
        "basin_size": None, "classification": "curated",
        "source_domains": ["geomorph"],
        "state": {
            "relief_intensity": 0.45, "erosion_maturity": 0.50, "process_energy": 0.50,
            "structural_order": 0.58, "water_presence": 0.60,
        },
    },
    "organic_complexity": {
        "name": "Organic Complexity — Karst Cathedral",
        "description": (
            "Curated state at maximum geomorphic complexity. Mature tropical "
            "karst — towers, caves, underground rivers, cenotes, speleothems. "
            "The most visually complex and alien terrestrial landscape."
        ),
        "basin_size": None, "classification": "curated",
        "source_domains": ["geomorph"],
        "state": {
            "relief_intensity": 0.92, "erosion_maturity": 0.72, "process_energy": 0.42,
            "structural_order": 0.48, "water_presence": 0.68,
        },
    },
}


# ============================================================================
# Helper Functions
# ============================================================================

def _gm_dist(a: Dict[str, float], b: Dict[str, float]) -> float:
    return math.sqrt(sum((a[p] - b[p]) ** 2 for p in GEOMORPH_PARAMETER_NAMES))

def _gm_nearest_canon(state: Dict[str, float]) -> tuple:
    best, bd = None, float("inf")
    for sid, c in GEOMORPH_CANONICAL_STATES.items():
        d = _gm_dist(state, c)
        if d < bd: best, bd = sid, d
    return best, bd

def _gm_nearest_visual(state: Dict[str, float]) -> tuple:
    best, bd = None, float("inf")
    for vid, vd in GEOMORPH_VISUAL_TYPES.items():
        d = _gm_dist(state, vd["center"])
        if d < bd: best, bd = vid, d
    return best, bd

def _gm_interp(a: Dict[str, float], b: Dict[str, float], t: float, pattern: str = "sinusoidal") -> Dict[str, float]:
    if pattern == "sinusoidal": alpha = 0.5 * (1.0 - math.cos(math.pi * t))
    elif pattern == "triangular": alpha = 2.0 * t if t <= 0.5 else 2.0 * (1.0 - t)
    elif pattern == "square": alpha = 0.0 if t < 0.5 else 1.0
    else: alpha = t
    return {p: a[p] + alpha * (b[p] - a[p]) for p in GEOMORPH_PARAMETER_NAMES}

def _gm_select_vocab(state: Dict[str, float]) -> Dict[str, List[str]]:
    selected = {}
    for cat, terms in GEOMORPH_VISUAL_VOCABULARY.items():
        if cat == "relief_character": idx = round(state["relief_intensity"] * (len(terms) - 1))
        elif cat == "erosion_stage": idx = round(state["erosion_maturity"] * (len(terms) - 1))
        elif cat == "process_signature": idx = round(state["process_energy"] * (len(terms) - 1))
        elif cat == "structural_pattern": idx = round(state["structural_order"] * (len(terms) - 1))
        elif cat == "water_relationship": idx = round(state["water_presence"] * (len(terms) - 1))
        elif cat == "light_terrain":
            v = (state["relief_intensity"] * 0.5 + state["water_presence"] * 0.3 + 0.2 * 0.5)
            idx = round(v * (len(terms) - 1))
        else: idx = 0
        idx = max(0, min(idx, len(terms) - 1))
        nb = [terms[max(0, idx - 1)], terms[idx], terms[min(len(terms) - 1, idx + 1)]]
        selected[cat] = list(dict.fromkeys(nb))
    return selected

def _gm_extract_keywords(text: str) -> Dict[str, List[str]]:
    tl = text.lower()
    matches = {"terrains": [], "processes": []}
    terrain_pats = {
        "river_valley": ["river", "valley", "gorge", "canyon", "fluvial", "stream"],
        "glacial_cirque": ["glacier", "glacial", "cirque", "moraine", "fjord", "arête", "alpine"],
        "volcanic_cone": ["volcano", "volcanic", "lava", "eruption", "crater", "magma", "basalt"],
        "sea_cliff": ["cliff", "coast", "sea stack", "arch", "wave-cut", "coastal erosion"],
        "sand_dune": ["dune", "sand", "desert", "erg", "barchan", "aeolian"],
        "karst_tower": ["karst", "limestone", "cave", "sinkhole", "stalactite", "cenote"],
        "alluvial_plain": ["alluvial", "floodplain", "delta", "plain", "flat", "sediment"],
        "desert_mesa": ["mesa", "butte", "plateau", "badlands", "caprock", "canyon"],
        "barrier_beach": ["beach", "spit", "barrier", "lagoon", "shore", "tombolo"],
        "loess_plateau": ["loess", "silt", "wind deposit", "gully"],
    }
    for tr, pats in terrain_pats.items():
        for p in pats:
            if p in tl: matches["terrains"].append(tr); break
    proc_pats = {
        "fluvial": ["river", "stream", "fluvial", "meander"],
        "glacial": ["glacier", "ice", "glacial", "moraine"],
        "coastal": ["wave", "coast", "tide", "shore"],
        "aeolian": ["wind", "aeolian", "dune", "sand"],
        "volcanic": ["volcano", "lava", "eruption", "magma"],
        "tectonic": ["tectonic", "fault", "fold", "plate", "earthquake"],
        "karst": ["karst", "dissolve", "limestone", "cave"],
        "mass_wasting": ["landslide", "rockfall", "debris", "slump"],
    }
    for pr, pats in proc_pats.items():
        for p in pats:
            if p in tl: matches["processes"].append(pr); break
    return matches


# ============================================================================
# LAYER 1 TOOLS
# ============================================================================

@mcp.tool()
def list_landform_processes() -> str:
    """List all 8 landform processes with agents and features. Layer 1 (0 tokens)."""
    result = {}
    for pid, pd in LANDFORM_PROCESSES.items():
        result[pid] = {"name": pd["name"], "agent": pd["agent"], "description": pd["description"],
                       "time_scale": pd["time_scale"], "visual_character": pd["visual_character"]}
    return json.dumps({"landform_processes": result, "total_processes": len(result)}, indent=2)

@mcp.tool()
def get_landform_process_details(process_id: str) -> str:
    """Get complete specification for a landform process. Layer 1 (0 tokens)."""
    if process_id not in LANDFORM_PROCESSES:
        return json.dumps({"error": f"Unknown: {process_id}", "available": list(LANDFORM_PROCESSES.keys())})
    return json.dumps(LANDFORM_PROCESSES[process_id], indent=2)

@mcp.tool()
def list_terrain_types() -> str:
    """List all 10 terrain types with process and character. Layer 1 (0 tokens)."""
    result = {}
    for tid, td in TERRAIN_TYPES.items():
        result[tid] = {"name": td["name"], "process": td["process"], "description": td["description"],
                       "structural_character": td["structural_character"]}
    return json.dumps({"terrain_types": result, "total_types": len(result)}, indent=2)

@mcp.tool()
def get_terrain_type_details(terrain_id: str) -> str:
    """Get complete specification for a terrain type. Layer 1 (0 tokens)."""
    if terrain_id not in TERRAIN_TYPES:
        return json.dumps({"error": f"Unknown: {terrain_id}", "available": list(TERRAIN_TYPES.keys())})
    return json.dumps(TERRAIN_TYPES[terrain_id], indent=2)

@mcp.tool()
def list_erosion_intensities() -> str:
    """List all 5 erosion intensity grades. Layer 1 (0 tokens)."""
    return json.dumps({"erosion_intensities": EROSION_INTENSITY, "total": len(EROSION_INTENSITY)}, indent=2)


# ============================================================================
# LAYER 2 TOOLS
# ============================================================================

@mcp.tool()
def classify_geomorph_intent(user_intent: str) -> str:
    """Classify geomorphic intent from user description. Layer 2 (0 tokens)."""
    matches = _gm_extract_keywords(user_intent)
    primary = matches["terrains"][0] if matches["terrains"] else "river_valley"
    process = matches["processes"][0] if matches["processes"] else TERRAIN_TYPES[primary]["process"]
    total = sum(len(v) for v in matches.values())
    conf = min(total / 3.0, 1.0)
    td = TERRAIN_TYPES[primary]
    return json.dumps({
        "primary_terrain": primary, "terrain_details": {"name": td["name"], "process": td["process"]},
        "primary_process": process, "confidence": round(max(conf, 0.3), 2),
        "matched_keywords": matches,
    }, indent=2)

@mcp.tool()
def map_geomorph_parameters(
    terrain_id: str, intensity: str = "moderate", emphasis: str = "balanced",
) -> str:
    """Map terrain type to complete visual parameters. Layer 2 (0 tokens)."""
    if terrain_id not in TERRAIN_TYPES:
        return json.dumps({"error": f"Unknown: {terrain_id}", "available": list(TERRAIN_TYPES.keys())})
    td = TERRAIN_TYPES[terrain_id]
    state = GEOMORPH_CANONICAL_STATES.get(terrain_id, GEOMORPH_CANONICAL_STATES["river_valley"])
    vt, vd = _gm_nearest_visual(state); vdata = GEOMORPH_VISUAL_TYPES[vt]
    vocab = _gm_select_vocab(state)
    return json.dumps({
        "terrain_id": terrain_id, "terrain_name": td["name"], "process": td["process"],
        "intensity": intensity, "emphasis": emphasis, "state": state,
        "nearest_visual_type": vt, "visual_distance": round(vd, 4),
        "visual_markers": td["visual_markers"], "color_palette": td["color_palette"],
        "structural_character": td["structural_character"],
        "optical_properties": vdata["optical"], "keywords": vdata["keywords"],
        "color_associations": vdata["color_associations"], "full_vocabulary": vocab,
    }, indent=2)

@mcp.tool()
def enhance_geomorph_prompt(
    user_intent: str, terrain_override: Optional[str] = None, intensity: str = "moderate",
) -> str:
    """Prepare complete geomorphic enhancement for Claude synthesis. Layer 3 interface."""
    classification = json.loads(classify_geomorph_intent(user_intent))
    terrain_id = terrain_override or classification["primary_terrain"]
    params = json.loads(map_geomorph_parameters(terrain_id=terrain_id, intensity=intensity))
    return json.dumps({
        "original_intent": user_intent, "intensity": intensity,
        "classification": classification, "geomorph_specification": params,
        "synthesis_instructions": {
            "task": "Synthesize image prompt with geomorphically accurate landscape vocabulary",
            "guidelines": [
                "Use visual_markers for process-specific landform detail",
                "Reference color_palette for geologically accurate colouring",
                "Translate structural_character into compositional geometry",
                "Name specific landform features — arête, moraine, sea stack, not just 'rocky'",
                "Describe light interaction with terrain — raking shadows, atmospheric haze, water reflection",
                "Include scale reference where possible — tree, person, building against landform",
            ],
        },
    }, indent=2)


# ============================================================================
# PHASE 2.6/2.7 TOOLS
# ============================================================================

@mcp.tool()
def get_geomorph_canonical_states() -> str:
    """List all 10 canonical geomorphic states with 5D coordinates. Layer 1 (0 tokens)."""
    result = {}
    for sid, coords in GEOMORPH_CANONICAL_STATES.items():
        vt, vd = _gm_nearest_visual(coords)
        result[sid] = {"coordinates": coords, "nearest_visual_type": vt, "visual_distance": round(vd, 4)}
    return json.dumps({"canonical_states": result, "parameter_names": GEOMORPH_PARAMETER_NAMES,
                       "dimensionality": GEOMORPH_DIMENSIONALITY, "total_states": len(result)}, indent=2)

@mcp.tool()
def get_geomorph_visual_types() -> str:
    """List all 6 visual types with keywords and optical properties. Layer 1 (0 tokens)."""
    result = {}
    for vid, vd in GEOMORPH_VISUAL_TYPES.items():
        result[vid] = {"center": vd["center"], "keywords": vd["keywords"],
                       "optical": vd["optical"], "color_associations": vd["color_associations"]}
    return json.dumps({"visual_types": result, "total_types": len(result),
                       "parameter_names": GEOMORPH_PARAMETER_NAMES}, indent=2)

@mcp.tool()
def list_geomorph_rhythmic_presets() -> str:
    """List all 5 Phase 2.6 rhythmic presets. Layer 2 (0 tokens)."""
    result = {}
    for n, c in GEOMORPH_RHYTHMIC_PRESETS.items():
        result[n] = {"period": c["period"], "state_a": c["state_a"], "state_b": c["state_b"],
                     "pattern": c["pattern"], "description": c["description"]}
    return json.dumps({"presets": result, "total_presets": len(result),
                       "periods": sorted(set(c["period"] for c in GEOMORPH_RHYTHMIC_PRESETS.values()))}, indent=2)

@mcp.tool()
def apply_geomorph_rhythmic_preset(preset_name: str) -> str:
    """Apply a curated geomorphic rhythmic preset. Layer 2 (0 tokens)."""
    if preset_name not in GEOMORPH_RHYTHMIC_PRESETS:
        return json.dumps({"error": f"Unknown: {preset_name}", "available": list(GEOMORPH_RHYTHMIC_PRESETS.keys())})
    cfg = GEOMORPH_RHYTHMIC_PRESETS[preset_name]
    sa = GEOMORPH_CANONICAL_STATES[cfg["state_a"]]; sb = GEOMORPH_CANONICAL_STATES[cfg["state_b"]]
    period = cfg["period"]; seq = []
    for step in range(period):
        t = step / period; state = _gm_interp(sa, sb, t, cfg["pattern"])
        vt, vd = _gm_nearest_visual(state)
        seq.append({"step": step, "phase": round(t, 4),
                     "state": {k: round(v, 4) for k, v in state.items()},
                     "nearest_visual_type": vt, "visual_distance": round(vd, 4)})
    return json.dumps({"preset": preset_name, "period": period, "pattern": cfg["pattern"],
                       "state_a": cfg["state_a"], "state_b": cfg["state_b"],
                       "description": cfg["description"], "sequence": seq, "total_steps": len(seq)}, indent=2)

@mcp.tool()
def generate_geomorph_rhythmic_sequence(
    state_a_id: str, state_b_id: str, oscillation_pattern: str = "sinusoidal",
    num_cycles: int = 3, steps_per_cycle: int = 20, phase_offset: float = 0.0,
) -> str:
    """Generate custom rhythmic oscillation between any two geomorphic states. Layer 2 (0 tokens)."""
    for sid in [state_a_id, state_b_id]:
        if sid not in GEOMORPH_CANONICAL_STATES:
            return json.dumps({"error": f"Unknown: {sid}", "available": list(GEOMORPH_CANONICAL_STATES.keys())})
    sa = GEOMORPH_CANONICAL_STATES[state_a_id]; sb = GEOMORPH_CANONICAL_STATES[state_b_id]
    total = num_cycles * steps_per_cycle; seq = []
    for step in range(total):
        t = (step / steps_per_cycle + phase_offset) % 1.0
        state = _gm_interp(sa, sb, t, oscillation_pattern)
        vt, vd = _gm_nearest_visual(state)
        seq.append({"step": step, "cycle": step // steps_per_cycle, "phase": round(t, 4),
                     "state": {k: round(v, 4) for k, v in state.items()},
                     "nearest_visual_type": vt, "visual_distance": round(vd, 4)})
    return json.dumps({"state_a": state_a_id, "state_b": state_b_id, "pattern": oscillation_pattern,
                       "num_cycles": num_cycles, "steps_per_cycle": steps_per_cycle,
                       "phase_offset": phase_offset, "total_steps": total, "sequence": seq}, indent=2)

@mcp.tool()
def compute_geomorph_distance(id_1: str, id_2: str) -> str:
    """Compute distance between two geomorphic states. Layer 2 (0 tokens)."""
    for sid in [id_1, id_2]:
        if sid not in GEOMORPH_CANONICAL_STATES:
            return json.dumps({"error": f"Unknown: {sid}", "available": list(GEOMORPH_CANONICAL_STATES.keys())})
    a = GEOMORPH_CANONICAL_STATES[id_1]; b = GEOMORPH_CANONICAL_STATES[id_2]
    diffs = {p: round(b[p] - a[p], 4) for p in GEOMORPH_PARAMETER_NAMES}
    return json.dumps({"id_1": id_1, "id_2": id_2, "euclidean_distance": round(_gm_dist(a, b), 4),
                       "per_parameter_diff": diffs, "dominant_axis": max(diffs, key=lambda p: abs(diffs[p]))}, indent=2)

@mcp.tool()
def compute_geomorph_trajectory(start_id: str, end_id: str, num_steps: int = 20) -> str:
    """Compute smooth trajectory between two geomorphic states. Layer 2 (0 tokens)."""
    for sid in [start_id, end_id]:
        if sid not in GEOMORPH_CANONICAL_STATES:
            return json.dumps({"error": f"Unknown: {sid}", "available": list(GEOMORPH_CANONICAL_STATES.keys())})
    a = GEOMORPH_CANONICAL_STATES[start_id]; b = GEOMORPH_CANONICAL_STATES[end_id]
    traj = []
    for i in range(num_steps + 1):
        t = i / num_steps
        state = {p: round(a[p] + t * (b[p] - a[p]), 4) for p in GEOMORPH_PARAMETER_NAMES}
        vt, vd = _gm_nearest_visual(state); nc, cd = _gm_nearest_canon(state)
        traj.append({"step": i, "t": round(t, 4), "state": state, "nearest_visual_type": vt,
                      "visual_distance": round(vd, 4), "nearest_canonical": nc, "canonical_distance": round(cd, 4)})
    return json.dumps({"start": start_id, "end": end_id, "total_distance": round(_gm_dist(a, b), 4),
                       "num_steps": num_steps, "trajectory": traj}, indent=2)

@mcp.tool()
def extract_geomorph_visual_vocabulary(
    state: Optional[Dict[str, float]] = None, geomorph_id: Optional[str] = None, strength: float = 1.0,
) -> str:
    """Extract visual vocabulary from geomorphic parameter coordinates. Layer 2 (0 tokens)."""
    if state is None and geomorph_id is None:
        return json.dumps({"error": "Provide either state or geomorph_id"})
    if geomorph_id is not None:
        if geomorph_id not in GEOMORPH_CANONICAL_STATES:
            return json.dumps({"error": f"Unknown: {geomorph_id}", "available": list(GEOMORPH_CANONICAL_STATES.keys())})
        state = GEOMORPH_CANONICAL_STATES[geomorph_id]
    for p in GEOMORPH_PARAMETER_NAMES:
        if p not in state:
            return json.dumps({"error": f"Missing: {p}", "required": GEOMORPH_PARAMETER_NAMES})
    vt, vd = _gm_nearest_visual(state); vdata = GEOMORPH_VISUAL_TYPES[vt]
    vocab = _gm_select_vocab(state); nc, cd = _gm_nearest_canon(state)
    return json.dumps({
        "nearest_visual_type": vt, "distance": round(vd, 4),
        "keywords": vdata["keywords"], "optical_properties": vdata["optical"],
        "color_associations": vdata["color_associations"],
        "nearest_canonical_state": nc, "canonical_distance": round(cd, 4),
        "vocabulary_by_category": vocab, "strength": strength,
        "input_state": {k: round(v, 4) for k, v in state.items()},
    }, indent=2)

@mcp.tool()
def list_geomorph_attractor_presets() -> str:
    """List all 7 attractor presets. Layer 2 (0 tokens)."""
    result = {}
    for aid, ad in GEOMORPH_ATTRACTOR_PRESETS.items():
        vt, vd = _gm_nearest_visual(ad["state"])
        result[aid] = {"name": ad["name"], "description": ad["description"],
                       "basin_size": ad["basin_size"], "classification": ad["classification"],
                       "source_domains": ad["source_domains"], "state": ad["state"],
                       "nearest_visual_type": vt, "visual_distance": round(vd, 4)}
    return json.dumps({"attractor_presets": result, "total_presets": len(result),
                       "parameter_names": GEOMORPH_PARAMETER_NAMES}, indent=2)

@mcp.tool()
def generate_geomorph_attractor_prompt(
    attractor_id: str = "", custom_state: Optional[Dict[str, float]] = None,
    mode: str = "composite", style_modifier: str = "", keyframe_count: int = 4,
) -> str:
    """Generate image prompt from attractor state. Modes: composite, split_view, sequence. Layer 2 (0 tokens)."""
    ameta = None
    if custom_state is not None:
        for p in GEOMORPH_PARAMETER_NAMES:
            if p not in custom_state:
                return json.dumps({"error": f"Missing: {p}", "required": GEOMORPH_PARAMETER_NAMES})
        state = custom_state
    elif attractor_id in GEOMORPH_ATTRACTOR_PRESETS:
        ameta = GEOMORPH_ATTRACTOR_PRESETS[attractor_id]; state = ameta["state"]
    else:
        return json.dumps({"error": "Provide attractor_id or custom_state",
                           "available": list(GEOMORPH_ATTRACTOR_PRESETS.keys())})
    vt, vd = _gm_nearest_visual(state); vdata = GEOMORPH_VISUAL_TYPES[vt]
    vocab = _gm_select_vocab(state); nc, cd = _gm_nearest_canon(state)
    prefix = f"{style_modifier}, " if style_modifier else ""

    if mode == "composite":
        all_kw = list(vdata["keywords"])
        for ct in vocab.values(): all_kw.extend(ct)
        seen = set(); unique = [kw for kw in all_kw if kw not in seen and not seen.add(kw)]
        return json.dumps({
            "mode": "composite", "prompt": prefix + ", ".join(unique),
            "nearest_visual_type": vt, "visual_distance": round(vd, 4), "nearest_canonical_state": nc,
            "optical_properties": vdata["optical"], "color_associations": vdata["color_associations"],
            "attractor": {"id": attractor_id or "custom",
                          "name": ameta["name"] if ameta else "Custom",
                          "basin_size": ameta["basin_size"] if ameta else None,
                          "classification": ameta["classification"] if ameta else "custom"},
            "state": {k: round(v, 4) for k, v in state.items()},
        }, indent=2)
    elif mode == "split_view":
        panels = {cat: {"prompt": prefix + ", ".join(terms), "terms": terms} for cat, terms in vocab.items()}
        return json.dumps({
            "mode": "split_view", "panels": panels, "nearest_visual_type": vt,
            "optical_properties": vdata["optical"], "color_associations": vdata["color_associations"],
            "attractor": {"id": attractor_id or "custom",
                          "name": ameta["name"] if ameta else "Custom",
                          "classification": ameta["classification"] if ameta else "custom"},
            "state": {k: round(v, 4) for k, v in state.items()},
        }, indent=2)
    elif mode == "sequence":
        best_preset, best_diff = None, float("inf")
        target_period = None
        if ameta and ameta.get("basin_size"):
            try: target_period = int(attractor_id.replace("period_", ""))
            except ValueError: pass
        if target_period is None: target_period = 30
        for pn, pc in GEOMORPH_RHYTHMIC_PRESETS.items():
            diff = abs(pc["period"] - target_period)
            if diff < best_diff: best_diff = diff; best_preset = pn
        cfg = GEOMORPH_RHYTHMIC_PRESETS[best_preset]
        sa = GEOMORPH_CANONICAL_STATES[cfg["state_a"]]; sb = GEOMORPH_CANONICAL_STATES[cfg["state_b"]]
        period = cfg["period"]; step_size = max(1, period // keyframe_count)
        keyframes = []
        for ki in range(keyframe_count):
            step = (ki * step_size) % period; t = step / period
            ks = _gm_interp(sa, sb, t, cfg["pattern"])
            kvt, kvd = _gm_nearest_visual(ks); kvdata = GEOMORPH_VISUAL_TYPES[kvt]; kv = _gm_select_vocab(ks)
            all_kw = list(kvdata["keywords"])
            for ct in kv.values(): all_kw.extend(ct)
            seen = set(); unique = [kw for kw in all_kw if kw not in seen and not seen.add(kw)]
            keyframes.append({"keyframe": ki, "step": step, "phase": round(t, 4),
                              "prompt": prefix + ", ".join(unique),
                              "nearest_visual_type": kvt, "visual_distance": round(kvd, 4),
                              "state": {k: round(v, 4) for k, v in ks.items()}})
        return json.dumps({
            "mode": "sequence", "preset_used": best_preset, "preset_period": period,
            "keyframe_count": keyframe_count, "keyframes": keyframes,
            "attractor": {"id": attractor_id or "custom",
                          "name": ameta["name"] if ameta else "Custom",
                          "classification": ameta["classification"] if ameta else "custom"},
        }, indent=2)
    else:
        return json.dumps({"error": f"Unknown mode: {mode}", "available": ["composite", "split_view", "sequence"]})

@mcp.tool()
def generate_geomorph_sequence_prompts(
    preset_name: str, keyframe_count: int = 4, style_modifier: str = "",
) -> str:
    """Generate keyframe prompts from a Phase 2.6 rhythmic preset. Layer 2 (0 tokens)."""
    if preset_name not in GEOMORPH_RHYTHMIC_PRESETS:
        return json.dumps({"error": f"Unknown: {preset_name}", "available": list(GEOMORPH_RHYTHMIC_PRESETS.keys())})
    cfg = GEOMORPH_RHYTHMIC_PRESETS[preset_name]
    sa = GEOMORPH_CANONICAL_STATES[cfg["state_a"]]; sb = GEOMORPH_CANONICAL_STATES[cfg["state_b"]]
    period = cfg["period"]; step_size = max(1, period // keyframe_count)
    prefix = f"{style_modifier}, " if style_modifier else ""
    keyframes = []
    for ki in range(keyframe_count):
        step = (ki * step_size) % period; t = step / period
        ks = _gm_interp(sa, sb, t, cfg["pattern"])
        kvt, kvd = _gm_nearest_visual(ks); kvdata = GEOMORPH_VISUAL_TYPES[kvt]; kv = _gm_select_vocab(ks)
        all_kw = list(kvdata["keywords"])
        for ct in kv.values(): all_kw.extend(ct)
        seen = set(); unique = [kw for kw in all_kw if kw not in seen and not seen.add(kw)]
        keyframes.append({"keyframe": ki, "step": step, "phase": round(t, 4),
                          "prompt": prefix + ", ".join(unique),
                          "nearest_visual_type": kvt, "visual_distance": round(kvd, 4),
                          "state": {k: round(v, 4) for k, v in ks.items()}})
    return json.dumps({"preset": preset_name, "period": period,
                       "keyframe_count": keyframe_count, "keyframes": keyframes}, indent=2)


# ============================================================================
# AESTHETIC DECOMPOSITION — inverse pipeline (Layer 2, 0 tokens)
# ============================================================================
# Text description → 5D geomorphic coordinates.
# Completes the round-trip:
#   coordinates → prompt → image → description → coordinates
#                                                 ↑ THIS SECTION
#
# Algorithm: tokenize description → score each of 6 visual types by
# keyword/optical/color matching → softmax blend → weighted coordinate average.
# Confidence = how much geomorphic vocabulary is present (NOT image quality).

_DECOMPOSE_STOP_WORDS = frozenset({
    'a', 'an', 'the', 'in', 'on', 'at', 'to', 'of', 'for', 'with',
    'by', 'from', 'and', 'or', 'but', 'as', 'is', 'are', 'was', 'were',
    'be', 'been', 'being', 'has', 'have', 'had', 'do', 'does', 'did',
    'no', 'not', 'all', 'its', 'this', 'that', 'into', 'over',
})

# Tuning constants
_DEC_SUBSTR_WEIGHT = 1.0       # Full fragment found as substring
_DEC_WORD_WEIGHT = 0.3         # Individual word overlap
_DEC_OPTICAL_WEIGHT = 0.5      # Optical property value match
_DEC_COLOR_WEIGHT = 0.4        # Color association match
_DEC_SOFTMAX_TEMP = 1.5        # Higher = more uniform blending
_DEC_MIN_CONFIDENCE = 0.05     # Below this → domain not detected


def _decompose_tokenize(text: str):
    """Tokenize to (word_set, lowered_full_text)."""
    lower = text.lower()
    words = set(re.findall(r'[a-z]+(?:-[a-z]+)*', lower))
    return words, lower


def _decompose_extract_fragments(keyword: str) -> List[str]:
    """Extract matchable sub-phrases via sliding window (2-4 words)."""
    words = keyword.lower().split()
    frags = []
    if len(words) >= 3:
        frags.append(keyword.lower())
    for ws in [4, 3, 2]:
        for i in range(len(words) - ws + 1):
            frag = ' '.join(words[i:i + ws])
            content = [w for w in words[i:i + ws]
                       if len(w) > 3 and w not in _DECOMPOSE_STOP_WORDS]
            if content:
                frags.append(frag)
    return frags


def _decompose_score_visual_type(
    vtype_data: dict, words: set, full_text: str,
) -> tuple:
    """Score one visual type against description. Returns (score, matched_fragments)."""
    score = 0.0
    matched = []

    # Keyword fragment matching
    for kw in vtype_data.get("keywords", []):
        frags = _decompose_extract_fragments(kw)
        best_s, best_f = 0.0, None
        for frag in frags:
            if frag in full_text:
                if _DEC_SUBSTR_WEIGHT > best_s:
                    best_s, best_f = _DEC_SUBSTR_WEIGHT, frag
            else:
                fw = set(frag.split()) - _DECOMPOSE_STOP_WORDS
                if fw:
                    overlap = len(fw & words) / len(fw)
                    ws = overlap * _DEC_WORD_WEIGHT
                    if ws > best_s:
                        best_s, best_f = ws, frag
        if best_f and best_s > 0:
            score += best_s
            matched.append(best_f)

    # Optical property matching
    for pn, pv in vtype_data.get("optical", {}).items():
        pw = set(pv.lower().replace('_', ' ').split())
        po = len(pw & words)
        if po > 0:
            score += _DEC_OPTICAL_WEIGHT * (po / len(pw))
            matched.append(f"optical:{pv}")

    # Color association matching
    for color in vtype_data.get("color_associations", []):
        cl = color.lower()
        if cl in full_text:
            score += _DEC_COLOR_WEIGHT
            matched.append(f"color:{color}")
        else:
            cw = set(cl.split()) - _DECOMPOSE_STOP_WORDS
            if cw:
                co = len(cw & words)
                if co > 0:
                    score += _DEC_COLOR_WEIGHT * 0.5 * (co / len(cw))

    return score, matched


def _decompose_softmax(scores: Dict[str, float]) -> Dict[str, float]:
    """Softmax with temperature over visual type scores."""
    if not scores or max(scores.values()) == 0:
        n = len(scores)
        return {k: 1.0 / n for k in scores} if n > 0 else {}
    mx = max(scores.values())
    exps = {k: math.exp((v - mx) / _DEC_SOFTMAX_TEMP) for k, v in scores.items()}
    total = sum(exps.values())
    return {k: v / total for k, v in exps.items()}


def _decompose_blend(weights: Dict[str, float]) -> Dict[str, float]:
    """Weighted average of visual type centers → 5D coordinates."""
    result = {p: 0.0 for p in GEOMORPH_PARAMETER_NAMES}
    for vid, vd in GEOMORPH_VISUAL_TYPES.items():
        w = weights.get(vid, 0)
        if w > 0:
            for p in GEOMORPH_PARAMETER_NAMES:
                result[p] += w * vd["center"].get(p, 0)
    return result


@mcp.tool()
def decompose_geomorph_from_description(description: str) -> str:
    """Decompose text description into 5D geomorphic coordinates. Layer 2 (0 tokens).

    Inverse of the generative pipeline: text → coordinates.
    Uses keyword matching against the 6 visual vocabulary types
    (sculptured_vertical, flowing_depositional, wave_carved,
    dissolving_chemical, wind_sculpted, frozen_glacial).

    Confidence measures how much geomorphic vocabulary is present,
    NOT image quality. A non-landscape description gets low confidence.

    Args:
        description: Image description text (from Claude vision,
                     user text, or any aesthetic description).

    Returns:
        JSON with coordinates, confidence, nearest_type,
        matched_fragments, type_scores, type_weights.
    """
    words, full_text = _decompose_tokenize(description)

    type_scores = {}
    all_matched = []
    optical_matches = {}

    for vid, vd in GEOMORPH_VISUAL_TYPES.items():
        score, matched = _decompose_score_visual_type(vd, words, full_text)
        type_scores[vid] = score
        all_matched.extend(matched)
        for m in matched:
            if m.startswith("optical:"):
                val = m.split(":", 1)[1]
                for pn, pv in vd.get("optical", {}).items():
                    if pv == val:
                        optical_matches[pn] = val

    color_matches = [m.split(":", 1)[1] for m in all_matched if m.startswith("color:")]

    # Confidence
    max_score = max(type_scores.values()) if type_scores else 0
    first_vt = next(iter(GEOMORPH_VISUAL_TYPES.values()), {})
    max_possible = (len(first_vt.get("keywords", [])) * _DEC_SUBSTR_WEIGHT
                    + 3 * _DEC_OPTICAL_WEIGHT + 4 * _DEC_COLOR_WEIGHT)
    confidence = min(1.0, max_score / max_possible) if max_possible > 0 else 0.0

    if confidence < _DEC_MIN_CONFIDENCE:
        return json.dumps({
            "domain_id": "geomorphology",
            "coordinates": {p: 0.5 for p in GEOMORPH_PARAMETER_NAMES},
            "confidence": 0.0,
            "nearest_type": "",
            "nearest_type_distance": None,
            "type_scores": {k: round(v, 3) for k, v in type_scores.items()},
            "type_weights": {},
            "matched_fragments": [],
            "optical_match": {},
            "color_matches": [],
            "note": "Geomorphic vocabulary not detected in description",
        }, indent=2)

    # Blend
    weights = _decompose_softmax(type_scores)
    coordinates = _decompose_blend(weights)

    # Nearest type
    nearest = max(type_scores, key=type_scores.get)
    nc = GEOMORPH_VISUAL_TYPES[nearest]["center"]
    ndist = math.sqrt(sum((coordinates[p] - nc.get(p, 0)) ** 2
                          for p in GEOMORPH_PARAMETER_NAMES))

    unique_frags = list(dict.fromkeys(
        m for m in all_matched if not m.startswith(("optical:", "color:"))
    ))

    return json.dumps({
        "domain_id": "geomorphology",
        "coordinates": {k: round(v, 4) for k, v in coordinates.items()},
        "confidence": round(confidence, 4),
        "nearest_type": nearest,
        "nearest_type_distance": round(ndist, 4),
        "type_scores": {k: round(v, 3) for k, v in type_scores.items()},
        "type_weights": {k: round(v, 4) for k, v in weights.items()},
        "matched_fragments": unique_frags,
        "optical_match": optical_matches,
        "color_matches": color_matches,
    }, indent=2)


@mcp.tool()
def validate_geomorph_decomposition() -> str:
    """Round-trip fidelity test for decomposition. Layer 2 (0 tokens).

    For each visual type: takes its own keywords as the description,
    decomposes them back to coordinates, and measures reconstruction
    error against the original center.

    If the decomposer can't recover coordinates from the keywords
    that DEFINE the type, it can't handle real descriptions either.

    Returns:
        JSON with per-type accuracy, reconstruction error, and summary.
    """
    results = []
    for vid, vd in GEOMORPH_VISUAL_TYPES.items():
        desc = ". ".join(vd["keywords"])
        raw = json.loads(decompose_geomorph_from_description(desc))
        coords = raw["coordinates"]
        center = vd["center"]
        param_errors = {}
        for p in GEOMORPH_PARAMETER_NAMES:
            param_errors[p] = abs(center.get(p, 0) - coords.get(p, 0))
        recon_err = sum(param_errors.values()) / len(param_errors)
        results.append({
            "type_id": vid,
            "confidence": raw["confidence"],
            "nearest_type": raw["nearest_type"],
            "correct_nearest": raw["nearest_type"] == vid,
            "reconstruction_error": round(recon_err, 4),
            "param_errors": {k: round(v, 4) for k, v in param_errors.items()},
            "matched_count": len(raw["matched_fragments"]),
        })

    correct = sum(1 for r in results if r["correct_nearest"])
    avg_err = sum(r["reconstruction_error"] for r in results) / len(results)

    return json.dumps({
        "domain_id": "geomorphology",
        "total_types": len(results),
        "correct_nearest_count": correct,
        "nearest_accuracy": round(correct / len(results), 3),
        "mean_reconstruction_error": round(avg_err, 4),
        "per_type_results": results,
    }, indent=2)


# ============================================================================
# DOMAIN REGISTRY + SERVER INFO
# ============================================================================

@mcp.tool()
def get_geomorph_domain_registry_config() -> str:
    """Get domain config for Tier 4D emergent attractor discovery integration."""
    rp = {n: {"name": n, "period": c["period"], "state_a_id": c["state_a"], "state_b_id": c["state_b"],
              "pattern": c["pattern"], "description": c["description"]} for n, c in GEOMORPH_RHYTHMIC_PRESETS.items()}
    rv = {vt: vd["keywords"] for vt, vd in GEOMORPH_VISUAL_TYPES.items()}
    return json.dumps({
        "domain_id": "geomorph", "display_name": "Geomorphology",
        "description": "Landform process and terrain aesthetic composition at landscape scale",
        "mcp_server": "geomorphology-mcp",
        "parameter_names": GEOMORPH_PARAMETER_NAMES,
        "state_coordinates": GEOMORPH_CANONICAL_STATES,
        "presets": rp, "vocabulary": rv,
        "periods": sorted(set(c["period"] for c in GEOMORPH_RHYTHMIC_PRESETS.values())),
        "attractor_presets": {aid: {"name": ad["name"], "basin_size": ad["basin_size"],
                                     "classification": ad["classification"], "state": ad["state"]}
                              for aid, ad in GEOMORPH_ATTRACTOR_PRESETS.items()},
        "domain_registry_ready": True,
    }, indent=2)

@mcp.tool()
def get_server_info() -> str:
    """Get information about the Geomorphology MCP server."""
    return json.dumps({
        "name": "Geomorphology MCP",
        "version": "1.1.0-phase2.7+decompose",
        "architecture": "three_layer_olog",
        "description": (
            "Landform process and terrain composition at landscape scale. "
            "Complements Powers of Ten (geographic-continental range) and "
            "Patina & Weathering (same erosion physics, different scale). "
            "Based on physical geography, fluvial geomorphology, glaciology, "
            "coastal processes, volcanology, and structural geology."
        ),
        "domain_coverage": {
            "landform_processes": len(LANDFORM_PROCESSES), "terrain_types": len(TERRAIN_TYPES),
            "erosion_intensities": len(EROSION_INTENSITY),
            "canonical_states": len(GEOMORPH_CANONICAL_STATES),
            "visual_types": len(GEOMORPH_VISUAL_TYPES), "parameter_dimensions": GEOMORPH_DIMENSIONALITY,
        },
        "phase_2_6": {
            "presets": list(GEOMORPH_RHYTHMIC_PRESETS.keys()),
            "periods": sorted(set(c["period"] for c in GEOMORPH_RHYTHMIC_PRESETS.values())),
        },
        "phase_2_7": {
            "attractors": list(GEOMORPH_ATTRACTOR_PRESETS.keys()),
            "prompt_modes": ["composite", "split_view", "sequence"],
        },
        "scale_range": "landscape to continental (10² to 10⁷ m)",
        "decomposition": {
            "description": "Inverse pipeline: text description → 5D geomorphic coordinates",
            "tools": ["decompose_geomorph_from_description", "validate_geomorph_decomposition"],
            "visual_types_used": len(GEOMORPH_VISUAL_TYPES),
            "algorithm": "keyword/optical/color matching → softmax blend → weighted coordinate average",
            "cost": "0 tokens (Layer 2 deterministic)",
        },
        "cost_model": "0 tokens Layers 1-2, creative synthesis at Layer 3",
    }, indent=2)


if __name__ == "__main__":
    mcp.run()
