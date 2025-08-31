import { describe, it, expect, vi, afterEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Reversements from './Reversements';

vi.mock('@/hooks/useLandlords', () => ({
  useLandlords: vi.fn(() => ({ data: mockLandlords, isLoading: false })),
}));

vi.mock('@/hooks/useReversements', () => ({
  useReversements: vi.fn(() => ({ data: [], isLoading: false })),
  useCreateReversement: vi.fn(() => ({ mutate: mockCreateReversement, isLoading: false })),
  useUpdateReversement: vi.fn(() => ({ mutate: mockUpdateReversement, isLoading: false })),
  useDeleteReversement: vi.fn(() => ({ mutate: mockDeleteReversement, isLoading: false })),
}));

// Mock data
const mockLandlords = [
  { id: '1', nom: 'Doe', prenom: 'John', email: 'john@example.com' },
  { id: '2', nom: 'Smith', prenom: 'Jane', email: 'jane@example.com' },
];
const mockCreateReversement = vi.fn();
const mockUpdateReversement = vi.fn();
const mockDeleteReversement = vi.fn();

describe('Reversements Component', () => {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('renders the form and allows creating a reversement (normal case)', async () => {
    mockCreateReversement.mockResolvedValueOnce({});

    render(
      <QueryClientProvider client={queryClient}>
        <Reversements />
      </QueryClientProvider>
    );

    fireEvent.click(screen.getByText(/Nouveau Reversement/i));

    await waitFor(() => expect(screen.getByText('Créer un reversement')).toBeInTheDocument());

    fireEvent.change(screen.getByLabelText(/Bailleur/i), { target: { value: '1' } });
    fireEvent.change(screen.getByLabelText(/Mois/i), { target: { value: 'Janvier' } });
    fireEvent.change(screen.getByLabelText(/Année/i), { target: { value: '2024' } });
    fireEvent.change(screen.getByLabelText(/Date de versement/i), { target: { value: '2024-01-15' } });
    fireEvent.change(screen.getByLabelText(/Mode de versement/i), { target: { value: 'VIREMENT' } });
    fireEvent.change(screen.getByLabelText(/Référence de versement/i), { target: { value: 'REF123' } });
    fireEvent.change(screen.getByLabelText(/Montant loyers \(€\)/i), { target: { value: '1000' } });
    fireEvent.change(screen.getByLabelText(/Montant gestion \(€\)/i), { target: { value: '100' } });
    fireEvent.change(screen.getByLabelText(/Montant dépenses \(€\)/i), { target: { value: '50' } });
    fireEvent.change(screen.getByLabelText(/Montant net \(€\)/i), { target: { value: '850' } });
    fireEvent.change(screen.getByLabelText(/Mois/i), { target: { value: 'Janvier' } });
    fireEvent.change(screen.getByLabelText(/Année/i), { target: { value: '2024' } });
    fireEvent.change(screen.getByLabelText(/Date de versement/i), { target: { value: '2024-01-15' } });
    fireEvent.change(screen.getByLabelText(/Mode de versement/i), { target: { value: 'VIREMENT' } });
    fireEvent.change(screen.getByLabelText(/Référence de versement/i), { target: { value: 'REF123' } });
    fireEvent.change(screen.getByLabelText(/Montant loyers \(€\)/i), { target: { value: '1000' } });
    fireEvent.change(screen.getByLabelText(/Montant gestion \(€\)/i), { target: { value: '100' } });
    fireEvent.change(screen.getByLabelText(/Montant dépenses \(€\)/i), { target: { value: '50' } });
    fireEvent.change(screen.getByLabelText(/Montant net \(€\)/i), { target: { value: '850' } });
    

    fireEvent.click(screen.getByText(/Créer/i));

    await waitFor(() => {
      expect(mockCreateReversement).toHaveBeenCalled();
    });
  });

  it('handles error scenario when creation fails', async () => {
    mockCreateReversement.mockRejectedValueOnce(new Error('Creation failed'));

    render(
      <QueryClientProvider client={queryClient}>
        <Reversements />
      </QueryClientProvider>
    );

    fireEvent.click(screen.getByText(/Nouveau Reversement/i));

    await waitFor(() => expect(screen.getByText('Créer un reversement')).toBeInTheDocument());

    fireEvent.change(screen.getByLabelText(/Bailleur/i), { target: { value: '1' } });
    fireEvent.change(screen.getByLabelText(/Mois/i), { target: { value: 'Janvier' } });
    fireEvent.change(screen.getByLabelText(/Année/i), { target: { value: '2024' } });

    fireEvent.click(screen.getByText(/Créer/i));

    await waitFor(() => {
      expect(screen.getByText(/Erreur lors de la création/i)).toBeInTheDocument();
    });
  });

  it('handles error scenario when update fails', async () => {
    mockUpdateReversement.mockRejectedValueOnce(new Error('Update failed'));
  
    // Assume a reversement exists and edit modal is open
    // You may need to adjust this based on actual component logic
    render(
      <QueryClientProvider client={queryClient}>
        <Reversements />
      </QueryClientProvider>
    );
  
    // Simulate opening edit modal and submitting
    // Add necessary fireEvents here
  
    await waitFor(() => {
      expect(screen.getByText(/Erreur lors de la modification/i)).toBeInTheDocument();
    });
  });
  
  it('handles error scenario when deletion fails', async () => {
    mockDeleteReversement.mockRejectedValueOnce(new Error('Deletion failed'));
  
    render(
      <QueryClientProvider client={queryClient}>
        <Reversements />
      </QueryClientProvider>
    );
  
    // Simulate clicking delete and confirming
    // Add necessary fireEvents here
  
    await waitFor(() => {
      expect(screen.getByText(/Erreur lors de la suppression/i)).toBeInTheDocument();
    });
  });
});