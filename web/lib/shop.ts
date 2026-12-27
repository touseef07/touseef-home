// Reads the shop's data for the pages, from the same server the AI tools use.
import 'server-only';
import { serverSettings } from './settings';

export interface Product {
  id: string;
  name: string;
  category: string;
  price_pkr: number;
  stock: number;
  material: string;
  size: string;
  colour: string;
  serves: number | null;
  summary: string;
}

export interface Category {
  category: string;
  contains: string;
  products: number;
}

export interface Policy {
  id: string;
  title: string;
  text: string;
}

async function read<T>(path: string): Promise<T | null> {
  const { backendUrl, secret } = serverSettings();
  const answer = await fetch(`${backendUrl}${path}`, {
    headers: { 'x-relay-secret': secret }, next: { revalidate: 60 },
  });
  if (answer.status === 404) {
    return null;
  }
  if (!answer.ok) {
    throw new Error(`The shop server answered ${answer.status}.`);
  }
  return await answer.json() as T;
}

export const getCategories = async () => await read<Category[]>('/categories') ?? [];
export const getPolicies = async () => await read<Policy[]>('/policies') ?? [];
export const getProduct = (id: string) => read<Product>(`/products/${encodeURIComponent(id)}`);
export const getProducts = async (category?: string) =>
  await read<Product[]>(category ? `/products?category=${encodeURIComponent(category)}` : '/products') ?? [];
