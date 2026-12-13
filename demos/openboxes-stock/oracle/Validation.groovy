package grails.validation

import org.pih.warehouse.inventory.Errors

class ValidationException extends RuntimeException {
    ValidationException(String message, Errors errors) { super(message) }
}

class ConstraintAdapter {
    def command
    def methodMissing(String property, Object args) {
        Map options = args[0]
        def value = command.getProperty(property)
        if ((value == null && options.nullable == false)
                || (value != null && options.min != null && value < options.min)
                || (value instanceof CharSequence && options.blank == false && value.toString().trim().empty)) {
            command.errors.rejectValue(property, 'constraint')
        }
    }
}

/** Apply the pinned command's declared constraints in the in-memory adapter. */
trait Validateable {
    Errors errors = new Errors()
    boolean hasErrors() { !errors.messages.empty }

    boolean validate() {
        def rule = this.class.constraints.clone()
        rule.delegate = new ConstraintAdapter(command: this)
        rule.resolveStrategy = Closure.DELEGATE_FIRST
        rule()
        !hasErrors()
    }
}
