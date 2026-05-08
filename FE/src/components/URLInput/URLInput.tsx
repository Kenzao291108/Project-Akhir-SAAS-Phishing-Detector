import { useState } from 'react';
import type { AppState } from '../../types';
import { validateURL } from '../../utils/validateURL';
import styles from './URLInput.module.css';

interface URLInputProps {
  inputValue: string;
  onInputChange: (value: string) => void;
  onSubmit: () => void;
  state: AppState;
}

export function URLInput({ inputValue, onInputChange, onSubmit, state }: URLInputProps) {
  const [validationState, setValidationState] = useState<'idle' | 'valid' | 'invalid'>('idle');
  const isLoading = state.status === 'loading';
  const externalError = state.status === 'error' ? state.message : null;
  const hasValue = inputValue.trim().length > 0;
  const localValidationMessage = validationState === 'invalid' && hasValue
    ? 'Format URL tidak valid'
    : null;
  const errorMessage = localValidationMessage ?? externalError;

  const inputValidationClass = validationState === 'valid'
    ? styles.inputValid
    : validationState === 'invalid'
      ? styles.inputInvalid
      : '';

  const handlePasteFromClipboard = async () => {
    if (!navigator.clipboard?.readText) {
      return;
    }

    try {
      const text = await navigator.clipboard.readText();
      onInputChange(text.trim());
    } catch {
      // Ignore clipboard permission errors silently.
    }
  };

  return (
    <form
      className={styles.container}
      onSubmit={(event) => {
        event.preventDefault();
        const validation = validateURL(inputValue);
        if (!validation.valid) {
          setValidationState('invalid');
          return;
        }
        setValidationState('valid');
        onSubmit();
      }}
    >
      <div className={styles.inputWrapper}>
        <input
          type="text"
          className={`${styles.input} ${inputValidationClass}`.trim()}
          placeholder="Masukkan URL (contoh: https://example.com)"
          value={inputValue}
          onChange={(e) => {
            setValidationState('idle');
            onInputChange(e.target.value);
          }}
          onBlur={() => {
            if (!inputValue.trim()) {
              setValidationState('idle');
              return;
            }
            const validation = validateURL(inputValue);
            setValidationState(validation.valid ? 'valid' : 'invalid');
          }}
          disabled={isLoading}
          aria-label="URL input"
          aria-describedby={errorMessage ? 'url-error' : undefined}
        />
        <button
          type="button"
          className={styles.clipboardButton}
          onClick={() => {
            void handlePasteFromClipboard();
          }}
          disabled={isLoading}
        >
          Paste Clipboard
        </button>
        <button
          type="submit"
          className={styles.button}
          disabled={isLoading}
          aria-label="Cek URL"
        >
          {isLoading ? 'Memeriksa...' : 'Cek URL'}
        </button>
      </div>
      
      {errorMessage && (
        <div 
          id="url-error" 
          className={styles.errorMessage}
          role="alert"
        >
          {errorMessage}
        </div>
      )}
    </form>
  );
}
