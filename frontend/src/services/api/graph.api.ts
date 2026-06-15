import apiFetch from './index'
import { z } from 'zod'

export const GraphFilesSchema = z.object({ files: z.array(z.object({ path: z.string() })) })

export async function listGraphFiles(path: string) {
  return apiFetch(`/graph/files?path=${encodeURIComponent(path)}`)
}

export async function listGraphFunctions(path: string) {
  return apiFetch(`/graph/functions?path=${encodeURIComponent(path)}`)
}

export async function listGraphClasses(path: string) {
  return apiFetch(`/graph/classes?path=${encodeURIComponent(path)}`)
}

export async function listGraphDependencies(path: string) {
  return apiFetch(`/graph/dependencies?path=${encodeURIComponent(path)}`)
}
