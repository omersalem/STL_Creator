/**
 * useSkillRouter — Smart Skill Router
 *
 * Maps a prompt + engine to a specific skill file path.
 * Pure local logic. No AI. No network.
 *
 * Skill paths are relative to skills/ in the project root.
 * e.g. "cadquery/generate_bracket.md"
 */

import type { EngineType } from '../types';

// ─── Skill Catalog ────────────────────────────────────────────────────────────

export interface SkillDefinition {
  /** Relative path from skills/ root, e.g. "cadquery/generate_bracket.md" */
  path: string;
  /** Human-readable label shown in the UI */
  label: string;
  /** Engine this skill belongs to */
  engine: 'cadquery' | 'blender';
  /** Short description */
  description: string;
}

/** All available skills. These must correspond to actual files in skills/. */
export const SKILL_CATALOG: SkillDefinition[] = [
  // ── CadQuery skills ──────────────────────────────────────────────────────
  {
    path: 'cadquery/generate_bracket.md',
    label: 'Bracket',
    engine: 'cadquery',
    description: 'Flat or L-shaped parametric brackets with mounting holes',
  },
  {
    path: 'cadquery/generate_storage_box.md',
    label: 'Storage Box',
    engine: 'cadquery',
    description: 'Rectangular boxes, trays, enclosures and containers',
  },
  {
    path: 'cadquery/generate_cookie_cutter.md',
    label: 'Cookie Cutter',
    engine: 'cadquery',
    description: 'Thin-wall cutters and pastry shapers',
  },
  {
    path: 'cadquery/generate_gear.md',
    label: 'Gear',
    engine: 'cadquery',
    description: 'Spur gears, bevel gears, and mechanical drive components',
  },
  {
    path: 'cadquery/generate_enclosure.md',
    label: 'Enclosure',
    engine: 'cadquery',
    description: 'Electronics housings, project boxes, and wall-mount cases',
  },
  {
    path: 'cadquery/generate_mount.md',
    label: 'Mount / Clamp',
    engine: 'cadquery',
    description: 'Camera mounts, pipe clamps, and mechanical fixtures',
  },
  {
    path: 'cadquery/generate_thread.md',
    label: 'Threaded Part',
    engine: 'cadquery',
    description: 'Bolts, nuts, caps, and threaded adapters',
  },
  {
    path: 'cadquery/generate_stamp.md',
    label: 'Stamp / Seal',
    engine: 'cadquery',
    description: 'Wax seals, rubber stamps, and embossing tools',
  },
  {
    path: 'cadquery/generate_relief.md',
    label: 'Relief / Emboss',
    engine: 'cadquery',
    description: 'Bas-relief panels, raised text, engraved plaques',
  },
  {
    path: 'cadquery/generate_logo.md',
    label: 'Logo / Badge',
    engine: 'cadquery',
    description: 'Flat logo extrusions, badges, monograms',
  },
  {
    path: 'cadquery/generate_stl.md',
    label: 'Generic (CadQuery)',
    engine: 'cadquery',
    description: 'General-purpose CadQuery generation for unclassified models',
  },

  // ── Blender skills ───────────────────────────────────────────────────────
  {
    path: 'blender/generate_character.md',
    label: 'Character',
    engine: 'blender',
    description: 'Human figures, anime, and stylized characters',
  },
  {
    path: 'blender/generate_animal.md',
    label: 'Animal',
    engine: 'blender',
    description: 'Creatures, pets, wildlife, and fantasy beasts',
  },
  {
    path: 'blender/generate_statue.md',
    label: 'Statue / Bust',
    engine: 'blender',
    description: 'Portrait busts, monuments, and figurative sculpture',
  },
  {
    path: 'blender/generate_vase.md',
    label: 'Vase / Organic',
    engine: 'blender',
    description: 'Twisted vases, organic vessels, and free-form shapes',
  },
  {
    path: 'blender/generate_miniature.md',
    label: 'Miniature',
    engine: 'blender',
    description: 'Tabletop miniatures, DnD tokens, Warhammer figures',
  },
  {
    path: 'blender/generate_lithophane.md',
    label: 'Lithophane',
    engine: 'blender',
    description: 'Photo-to-lithophane panels and night light inserts',
  },
  {
    path: 'blender/generate_stl.md',
    label: 'Generic (Blender)',
    engine: 'blender',
    description: 'General-purpose Blender generation for unclassified organic models',
  },
];

// ─── Routing rule table ───────────────────────────────────────────────────────

interface RoutingRule {
  pattern: RegExp;
  skill: string; // path from SKILL_CATALOG
}

const CADQUERY_RULES: RoutingRule[] = [
  { pattern: /\b(cookie\s*cutter|pastry\s*cutter|biscuit\s*cutter)\b/i,                        skill: 'cadquery/generate_cookie_cutter.md' },
  { pattern: /\b(storage\s*box|tray|organizer|organiser|drawer|caddy|bin|shelf\s*insert)\b/i,   skill: 'cadquery/generate_storage_box.md' },
  { pattern: /\b(enclosure|electronics?\s*(box|case|housing)|project\s*box|wall.mount(ed)?\s*case)\b/i, skill: 'cadquery/generate_enclosure.md' },
  { pattern: /\b(bracket|baseplate|base\s*plate|angle\s*bracket|corner\s*bracket|mounting\s*plate)\b/i, skill: 'cadquery/generate_bracket.md' },
  { pattern: /\b(gear|spur\s*gear|bevel\s*gear|pinion|rack\s*and\s*pinion|sprocket)\b/i,        skill: 'cadquery/generate_gear.md' },
  { pattern: /\b(mount|clamp|clip|pipe\s*clamp|camera\s*mount|rail\s*mount|fixture)\b/i,        skill: 'cadquery/generate_mount.md' },
  { pattern: /\b(thread(ed)?|bolt|nut|cap\s*screw|hex\s*bolt|rod\s*end|adapter)\b/i,            skill: 'cadquery/generate_thread.md' },
  { pattern: /\b(stamp|wax\s*seal|rubber\s*stamp|seal|emboss(er)?)\b/i,                          skill: 'cadquery/generate_stamp.md' },
  { pattern: /\b(relief|bas.relief|raised\s*text|engraved?|deboss|plaque)\b/i,                   skill: 'cadquery/generate_relief.md' },
  { pattern: /\b(logo|badge|icon|monogram|brand|crest|coat\s*of\s*arms|emblem)\b/i,              skill: 'cadquery/generate_logo.md' },
  { pattern: /\b(box|case|container|holder)\b/i,                                                  skill: 'cadquery/generate_storage_box.md' },
];

const BLENDER_RULES: RoutingRule[] = [
  { pattern: /\b(character|human|person|figure|anime|chibi|superhero|warrior)\b/i,               skill: 'blender/generate_character.md' },
  { pattern: /\b(animal|dog|cat|wolf|bear|dragon|bird|horse|creature|beast|pet)\b/i,              skill: 'blender/generate_animal.md' },
  { pattern: /\b(statue|bust|portrait|monument|figurative|sculpture)\b/i,                         skill: 'blender/generate_statue.md' },
  { pattern: /\b(vase|vessel|jar|pot|organic|twisted?|flowing?|wave|blob|fluid)\b/i,              skill: 'blender/generate_vase.md' },
  { pattern: /\b(miniature|minifig|warhammer|tabletop|dnd|dungeon|rpg|token|figurine)\b/i,        skill: 'blender/generate_miniature.md' },
  { pattern: /\b(lithophane|litho|photo\s*3d|night\s*light\s*photo)\b/i,                          skill: 'blender/generate_lithophane.md' },
];

// ─── Router function ──────────────────────────────────────────────────────────

/**
 * Route a prompt + engine mode to the best matching skill path.
 * Returns the skill path string (relative to skills/).
 */
export function routeToSkill(prompt: string, engine: EngineType): string {
  const text = `${prompt}`.toLowerCase();

  if (engine === 'blender') {
    for (const rule of BLENDER_RULES) {
      if (rule.pattern.test(text)) return rule.skill;
    }
    return 'blender/generate_stl.md';
  }

  if (engine === 'cadquery') {
    for (const rule of CADQUERY_RULES) {
      if (rule.pattern.test(text)) return rule.skill;
    }
    return 'cadquery/generate_stl.md';
  }

  // auto — try blender-specific first, then cadquery
  for (const rule of BLENDER_RULES) {
    if (rule.pattern.test(text)) return rule.skill;
  }
  for (const rule of CADQUERY_RULES) {
    if (rule.pattern.test(text)) return rule.skill;
  }

  return 'cadquery/generate_stl.md'; // safe default
}

/**
 * Return all skill definitions for a given engine (used by manual override picker).
 */
export function getSkillsForEngine(engine: 'cadquery' | 'blender' | 'auto'): SkillDefinition[] {
  if (engine === 'auto') return SKILL_CATALOG;
  return SKILL_CATALOG.filter((s) => s.engine === engine);
}

/**
 * Look up a SkillDefinition by path.
 */
export function findSkill(path: string): SkillDefinition | undefined {
  return SKILL_CATALOG.find((s) => s.path === path);
}
