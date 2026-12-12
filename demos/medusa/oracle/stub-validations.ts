// target rules are out of scope: the original areRulesValidForContext is not bundled; callers pass no target rules
export function areRulesValidForContext(rules: any[]) { if (!rules?.length) return true; throw new Error("target rules out of scope") }
