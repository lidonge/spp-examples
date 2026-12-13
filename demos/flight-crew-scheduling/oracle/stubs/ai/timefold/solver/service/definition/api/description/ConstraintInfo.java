package ai.timefold.solver.service.definition.api.description;

import ai.timefold.solver.core.api.score.stream.ConstraintMetadata;

/** Stand-in for the platform's constraint description: only the id is used by the score calculation. */
public record ConstraintInfo(String id, String name, String description, ConstraintGroupInfo group) implements ConstraintMetadata {
}
