# PCB Concept Files

- `ug013_mhc014_pcb_concept.svg`: visual placement/floorplan concept.
- `BOM_concept.csv`: original preliminary component-class BOM.
- `BOM_schematic_draft.csv`: updated candidate MPNs and unresolved component selections.
- `placement_concept.csv`: approximate placement intent, not final CAD coordinates.
- `UG013_MHC014_SCHEMATIC_DESIGN.md`: pin-level schematic design draft and engineering gates.

The MHC-014 mesh-routing simulation has been independently rerun from the committed Python source; its six result sets reproduce the committed JSON values to the reported precision.

The PCB work remains a design draft. There is no validated native KiCad schematic, routed board, ERC/DRC report, Gerber set, drill file, or fabrication package yet. The proposed magnetic-hole memory array remains a separate research target and is not implemented by these conventional RS-485 components.
