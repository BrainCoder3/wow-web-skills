// eslint.config.mjs (flat config) - strict, accessible, boundary-enforcing. Adjust plugin imports to what you installed.
import { FlatCompat } from '@eslint/eslintrc'
const compat = new FlatCompat({ baseDirectory: import.meta.dirname })

export default [
  ...compat.extends('next/core-web-vitals', 'next/typescript'),
  {
    rules: {
      'no-console': ['error', { allow: ['warn', 'error'] }],
      '@typescript-eslint/no-explicit-any': 'error',
      '@typescript-eslint/consistent-type-imports': 'error',
      'react/jsx-no-target-blank': 'error',
      'react/no-danger': 'error',                 // dangerouslySetInnerHTML needs a reviewed exception comment
      'no-eval': 'error',
      'no-new-func': 'error',
      'no-restricted-syntax': ['error', { selector: "JSXAttribute[name.name='tabIndex'][value.value>0]", message: 'No positive tabIndex.' }],
      // module boundaries: features never import from app/, and only through a feature's index.ts
      'no-restricted-imports': ['error', {
        patterns: [
          { group: ['@/app/*'], message: 'Features and libs must not import from app/.' },
          { group: ['@/features/*/*', '!@/features/*/index'], message: 'Import a feature only through its public API (index.ts).' },
        ],
      }],
    },
  },
  { files: ['**/*.test.ts', '**/*.test.tsx', 'tests/**'], rules: { 'no-console': 'off' } },
]
// Also: install eslint-plugin-jsx-a11y (included via next/core-web-vitals partially) and enable its "strict" config for full coverage.
