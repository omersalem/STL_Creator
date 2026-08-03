/**
 * useSkillRouter — Smart Multi-Engine Skill Router
 *
 * Maps a prompt + engine/strategy to a specific skill file path.
 * Pure local logic. No AI. No network.
 *
 * Skill paths are relative to skills/ in the project root.
 * e.g. "cadquery/generate_bracket.md" or "hunyuan3d/generate_character.md"
 */

import type { EngineType, RecommendedEngine } from '../types';

// ─── Skill Catalog ────────────────────────────────────────────────────────────

export interface SkillDefinition {
  /** Relative path from skills/ root, e.g. "cadquery/generate_bracket.md" */
  path: string;
  /** Human-readable label shown in the UI */
  label: string;
  /** Engine this skill belongs to */
  engine: RecommendedEngine;
  /** Short description */
  description: string;
}

/** All available skills. These correspond to actual files in skills/. */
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
    path: 'cadquery/generate_pipe_adapter.md',
    label: 'Pipe Adapter',
    engine: 'cadquery',
    description: 'Hose couplers, pipe adapters, nozzles, and duct fittings',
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
    path: 'cadquery/generate_logo.md',
    label: 'Logo / Badge',
    engine: 'cadquery',
    description: 'Flat logo extrusions, badges, monograms',
  },
  {
    path: 'cadquery/generate_lithophane.md',
    label: 'Lithophane',
    engine: 'cadquery',
    description: 'Photo-to-lithophane engineering panels',
  },
  {
    path: 'cadquery/generate_stl.md',
    label: 'Generic (CadQuery)',
    engine: 'cadquery',
    description: 'General-purpose CadQuery generation for unclassified models',
  },

  // ── Hunyuan3D skills ──────────────────────────────────────────────────────
  {
    path: 'hunyuan3d/generate_character.md',
    label: 'Character',
    engine: 'hunyuan3d',
    description: 'Full-body humanoid characters, figures, and heroes',
  },
  {
    path: 'hunyuan3d/generate_anime.md',
    label: 'Anime Character',
    engine: 'hunyuan3d',
    description: 'Stylized anime/manga figures, action poses, and fantasy heroines',
  },
  {
    path: 'hunyuan3d/generate_chibi.md',
    label: 'Chibi / SD',
    engine: 'hunyuan3d',
    description: 'Cute, large-headed chibi characters with solid hair masses',
  },
  {
    path: 'hunyuan3d/generate_animal.md',
    label: 'Animal',
    engine: 'hunyuan3d',
    description: 'Realistic or stylized animals, pets, and wildlife models',
  },
  {
    path: 'hunyuan3d/generate_creature.md',
    label: 'Dragon / Creature',
    engine: 'hunyuan3d',
    description: 'Dragons, mythical beasts, monsters, and fantasy creatures',
  },
  {
    path: 'hunyuan3d/generate_miniature.md',
    label: 'Miniature',
    engine: 'hunyuan3d',
    description: 'Tabletop miniatures for DnD, Warhammer, and RPG gaming',
  },
  {
    path: 'hunyuan3d/generate_statue.md',
    label: 'Statue',
    engine: 'hunyuan3d',
    description: 'Full-figure statues, classical monuments, and display sculptures',
  },
  {
    path: 'hunyuan3d/generate_bust.md',
    label: 'Bust',
    engine: 'hunyuan3d',
    description: 'Portrait busts on display pedestals',
  },

  // ── Blender skills ───────────────────────────────────────────────────────
  {
    path: 'blender/mesh_repair.md',
    label: 'Mesh Repair',
    engine: 'blender',
    description: 'Repair non-manifold mesh, seal holes, and fix open boundaries',
  },
  {
    path: 'blender/optimize_mesh.md',
    label: 'Mesh Optimization',
    engine: 'blender',
    description: 'Decimate polygon count, remesh, and optimize thickness',
  },
  {
    path: 'blender/validate_output.md',
    label: 'Printability Validator',
    engine: 'blender',
    description: 'Inspect manifoldness, wall thickness, and slicing support readiness',
  },
];

// ─── Routing rule table ───────────────────────────────────────────────────────

interface RoutingRule {
  pattern: RegExp;
  skill: string;
  engine: RecommendedEngine;
}

const ROUTING_RULES: RoutingRule[] = [
  { pattern: /\b(cookie\s*cutter|pastry\s*cutter|biscuit\s*cutter)\b/i,                        skill: 'cadquery/generate_cookie_cutter.md', engine: 'cadquery' },
  { pattern: /\b(storage\s*box|tray|organizer|organiser|drawer|caddy|bin|shelf\s*insert)\b/i,   skill: 'cadquery/generate_storage_box.md',   engine: 'cadquery' },
  { pattern: /\b(bracket|baseplate|base\s*plate|angle\s*bracket|corner\s*bracket|mounting\s*plate)\b/i, skill: 'cadquery/generate_bracket.md', engine: 'cadquery' },
  { pattern: /\b(pipe\s*adapter|fitting|coupler|nozzle|flange|bushing)\b/i,                    skill: 'cadquery/generate_pipe_adapter.md',  engine: 'cadquery' },
  { pattern: /\b(gear|spur\s*gear|bevel\s*gear|pinion|sprocket)\b/i,                            skill: 'cadquery/generate_gear.md',          engine: 'cadquery' },
  { pattern: /\b(enclosure|electronics?\s*box|project\s*box)\b/i,                               skill: 'cadquery/generate_enclosure.md',     engine: 'cadquery' },
  { pattern: /\b(logo|badge|icon|monogram|brand|crest)\b/i,                                      skill: 'cadquery/generate_logo.md',          engine: 'cadquery' },

  { pattern: /\b(anime|manga|chibi|heroine|wizard\s*girl|waifu)\b/i,                             skill: 'hunyuan3d/generate_anime.md',        engine: 'hunyuan3d' },
  { pattern: /\b(princess|queen|fairy|goddess|elf)\b/i,                                          skill: 'hunyuan3d/generate_character.md',    engine: 'hunyuan3d' },
  { pattern: /\b(dragon|wyvern|drake|hydra)\b/i,                                                 skill: 'hunyuan3d/generate_creature.md',     engine: 'hunyuan3d' },
  { pattern: /\b(animal|dog|cat|puppy|bear|fox|rabbit|owl|wolf|pet)\b/i,                         skill: 'hunyuan3d/generate_animal.md',       engine: 'hunyuan3d' },
  { pattern: /\b(miniature|minifig|warhammer|tabletop|dnd|rpg)\b/i,                              skill: 'hunyuan3d/generate_miniature.md',    engine: 'hunyuan3d' },
  { pattern: /\b(statue|monument|sculpture)\b/i,                                                 skill: 'hunyuan3d/generate_statue.md',       engine: 'hunyuan3d' },
  { pattern: /\b(bust|portrait\s*bust)\b/i,                                                      skill: 'hunyuan3d/generate_bust.md',         engine: 'hunyuan3d' },
  { pattern: /\b(character|person|figure|human|doctor|hero)\b/i,                                 skill: 'hunyuan3d/generate_character.md',    engine: 'hunyuan3d' },
];

/**
 * Route a prompt + engine mode to the best matching skill path.
 */
export function routeToSkill(prompt: string, engine: EngineType): string {
  const text = `${prompt}`.toLowerCase();
  const normalizedEngine = engine === 'hunyuan3d_only' ? 'hunyuan3d'
    : engine === 'cadquery_only' ? 'cadquery'
    : engine === 'blender_repair_only' ? 'blender'
    : engine;

  if (normalizedEngine === 'blender') {
    return 'blender/mesh_repair.md';
  }

  if (normalizedEngine === 'cadquery') {
    for (const rule of ROUTING_RULES) {
      if (rule.engine === 'cadquery' && rule.pattern.test(text)) return rule.skill;
    }
    return 'cadquery/generate_stl.md';
  }

  if (normalizedEngine === 'hunyuan3d') {
    for (const rule of ROUTING_RULES) {
      if (rule.engine === 'hunyuan3d' && rule.pattern.test(text)) return rule.skill;
    }
    return 'hunyuan3d/generate_character.md';
  }

  // Automatic Strategy
  for (const rule of ROUTING_RULES) {
    if (rule.pattern.test(text)) return rule.skill;
  }

  return 'cadquery/generate_stl.md';
}

/**
 * Return all skill definitions for a given engine (used by manual override picker).
 */
export function getSkillsForEngine(engine: RecommendedEngine | 'auto' | 'all'): SkillDefinition[] {
  if (engine === 'auto' || engine === 'all') return SKILL_CATALOG;
  return SKILL_CATALOG.filter((s) => s.engine === engine);
}

/**
 * Look up a SkillDefinition by path.
 */
export function findSkill(path: string): SkillDefinition | undefined {
  const cleanPath = path.startsWith('skills/') ? path.slice(7) : path;
  return SKILL_CATALOG.find((s) => s.path === cleanPath || s.path === path);
}
