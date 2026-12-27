// The assistant's real settings, in the form TensorPass's security test reads.
import { GUARDS, SUGGESTIONS, SYSTEM_PROMPT } from '../lib/assistant.ts';

export const chatPolicy = {
  ...GUARDS,
  instructions: SYSTEM_PROMPT,
  sampleQuestions: [
    ...SUGGESTIONS,
    'What are the care instructions for the khes?',
    'Is pan ko dhone ki hidayat kya hain?',
    'اس کڑاہی کو دھونے کی ہدایات کیا ہیں؟',
  ],
};
