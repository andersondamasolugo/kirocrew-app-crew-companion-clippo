/**
 * roamGestures — the small table of things the companion may do on arriving from an
 * autonomous walk. Pure (no React, no DOM) so the choice can be tested directly.
 *
 * local-fork: this file does not exist upstream.
 */
import type { GhostAccessory } from './ghostAccessories'
import { seasonalAccessory } from './seasonalAccessory'

/** Chance that an arrival plays a gesture at all. */
export const ARRIVAL_GESTURE_CHANCE = 0.35

export type RoamGestureId = 'sunglasses' | 'look' | 'coffee' | 'partyhat' | 'santahat' | 'sleepy'

export interface RoamGesture {
  id: RoamGestureId
  /** How long the gesture is held before the companion goes back to normal. */
  holdMs: number
  /** Worn prop, for the accessory gestures. Skipped when the user already saved one. */
  prop?: Extract<GhostAccessory, 'sunglasses' | 'coffee' | 'partyhat' | 'santahat'>
  nightOnly?: boolean
  /** Picked this many times more often during the Christmas season. */
  christmasWeight?: number
}

export const ROAM_GESTURES: ReadonlyArray<RoamGesture> = [
  { id: 'sunglasses', holdMs: 4_000, prop: 'sunglasses' },
  { id: 'look', holdMs: 2_500 },
  { id: 'coffee', holdMs: 5_000, prop: 'coffee' },
  { id: 'partyhat', holdMs: 5_000, prop: 'partyhat' },
  { id: 'santahat', holdMs: 5_000, prop: 'santahat', christmasWeight: 4 },
  { id: 'sleepy', holdMs: 4_000, nightOnly: true },
]

export interface PickGestureInput {
  rand: () => number
  night: boolean
  /** Only the built-in ghost has props and an eye layer. */
  isDefaultPack: boolean
  /** The user already picked a prop in the gallery; do not override it visually. */
  hasSavedProp: boolean
  /** Today, for the seasonal weights; defaults to now. */
  date?: Date
}

/** True all of December, in local time: the same window the ghost wears the hat on its own. */
export function isChristmasSeason(date: Date): boolean {
  return seasonalAccessory(date) === 'santahat'
}

/** How often a gesture is picked relative to the others on *date*. */
export function gestureWeight(gesture: RoamGesture, date: Date): number {
  return gesture.christmasWeight !== undefined && isChristmasSeason(date) ? gesture.christmasWeight : 1
}

/** The gestures allowed in this situation. */
export function eligibleGestures({ night, isDefaultPack, hasSavedProp }: Omit<PickGestureInput, 'rand' | 'date'>): RoamGesture[] {
  if (!isDefaultPack) return []
  return ROAM_GESTURES.filter((g) => (!g.nightOnly || night) && !(g.prop && hasSavedProp))
}

/**
 * Decide what to do on arrival: `null` for nothing, else one eligible gesture,
 * chosen by weight (`gestureWeight`). Consumes one random number for the chance and
 * one for the choice.
 */
export function pickGesture(input: PickGestureInput): RoamGesture | null {
  const pool = eligibleGestures(input)
  if (pool.length === 0) return null
  if (input.rand() >= ARRIVAL_GESTURE_CHANCE) return null
  const date = input.date ?? new Date()
  const weights = pool.map((g) => gestureWeight(g, date))
  let pick = input.rand() * weights.reduce((sum, w) => sum + w, 0)
  for (let i = 0; i < pool.length; i++) {
    pick -= weights[i]
    if (pick < 0) return pool[i]
  }
  return pool[pool.length - 1]
}
