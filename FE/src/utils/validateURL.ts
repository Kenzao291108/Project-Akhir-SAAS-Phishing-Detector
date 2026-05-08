import type { ValidationResult } from '../types';

/**
 * Validates URL format
 * @param input - String to validate as URL
 * @returns ValidationResult with valid flag and optional error
 */
export function validateURL(input: string): ValidationResult {
  // Check for empty or whitespace-only strings
  if (!input || input.trim() === '') {
    return { valid: false, error: 'empty' };
  }

  // Check for valid URL format with http:// or https:// protocol
  try {
    const url = new URL(input);
    
    // Ensure protocol is http or https
    if (url.protocol !== 'http:' && url.protocol !== 'https:') {
      return { valid: false, error: 'invalid_format' };
    }
    
    // Ensure there's a valid hostname
    if (!url.hostname || url.hostname.length === 0) {
      return { valid: false, error: 'invalid_format' };
    }
    
    return { valid: true };
  } catch {
    // URL constructor throws for invalid URLs
    return { valid: false, error: 'invalid_format' };
  }
}
