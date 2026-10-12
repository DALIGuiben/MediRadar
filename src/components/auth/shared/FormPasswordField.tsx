import { forwardRef } from "react";
import type { InputHTMLAttributes } from "react";
import { PasswordInput } from "../PasswordInput";

interface FormPasswordFieldProps
  extends Omit<InputHTMLAttributes<HTMLInputElement>, "type"> {
  id: string;
  label: string;
  error?: string;
}

export const FormPasswordField = forwardRef<
  HTMLInputElement,
  FormPasswordFieldProps
>(function FormPasswordField({ id, label, error, ...inputProps }, ref) {
  const errorId = `${id}-error`;

  return (
    <div>
      <label htmlFor={id} className="auth-label">
        {label}
      </label>
      <PasswordInput
        {...inputProps}
        ref={ref}
        id={id}
        aria-describedby={error ? errorId : undefined}
        hasError={Boolean(error)}
        className="mt-2 px-4 pr-12"
      />
      {error && (
        <p id={errorId} className="auth-error" role="alert">
          {error}
        </p>
      )}
    </div>
  );
});
