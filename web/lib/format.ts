export const rupees = (amount: number) => `Rs ${amount.toLocaleString('en-US')}`;

export const titleCase = (word: string) => word.charAt(0).toUpperCase() + word.slice(1);
