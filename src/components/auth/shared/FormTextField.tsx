import { forwardRef } from "react";
import type { InputHTMLAttributes } from "react";

interface FormTextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  id: string;
  label: string;
  error?: string;
}

export const FormTextField = forwardRef<HTMLInputElement, FormTextFieldProps>(
  function FormTextField(
    { id, label, error, className = "", ...inputProps },
    ref,
  ) {
    const errorId = `${id}-error`;

    return (
      <div>
        <label htmlFor={id} className="auth-label">
          {label}
        </label>
        <input
          {...inputProps}
          ref={ref}
          id={id}
          aria-invalid={Boolean(error)}
          aria-describedby={error ? errorId : undefined}
          className={`auth-input mt-2 px-4 ${className}`}
        />
        {error && (
          <p id={errorId} className="auth-error" role="alert">
            {error}
          </p>
        )}
      </div>
    );
  },
);
