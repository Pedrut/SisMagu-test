import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Button, Grid, MenuItem, Paper, Stack, TextField } from '@mui/material';
import SaveIcon from '@mui/icons-material/Save';
import SwapVertIcon from '@mui/icons-material/SwapVert';
import { api, Page, Product } from '../api';
import { Section } from '../ui/Section';
import { DataGrid } from './DataGrid';

const productEmpty = { name: '', internal_code: '', barcode: '', category: 'Agua Mineral', line: '', brand: '', unit: 'UN', cost_price: '0', sale_price: '0', minimum_stock: '0', current_stock: '0', is_active: true };
const movementEmpty = { product_id: '', movement_type: 'purchase', quantity: '1', unit_cost: '', description: '' };

export function ProductsPage() {
  const queryClient = useQueryClient();
  const [product, setProduct] = useState(productEmpty);
  const [movement, setMovement] = useState(movementEmpty);
  const { data } = useQuery({ queryKey: ['products'], queryFn: async () => (await api.get<Page<Product>>('/products')).data });
  const productMutation = useMutation({ mutationFn: async () => api.post('/products', product), onSuccess: () => { setProduct(productEmpty); queryClient.invalidateQueries({ queryKey: ['products'] }); } });
  const movementMutation = useMutation({ mutationFn: async () => api.post('/stock/movements', { ...movement, product_id: Number(movement.product_id) }), onSuccess: () => { setMovement(movementEmpty); queryClient.invalidateQueries({ queryKey: ['products'] }); } });

  return (
    <Section title="Produtos e estoque">
      <Grid container spacing={2}>
        <Grid item xs={12} md={4}>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec', mb: 2 }}>
            <Stack spacing={2}>
              {Object.keys(productEmpty).filter((key) => key !== 'is_active').map((key) => (
                <TextField key={key} label={key} value={String(product[key as keyof typeof productEmpty])} onChange={(event) => setProduct({ ...product, [key]: event.target.value })} size="small" />
              ))}
              <Button startIcon={<SaveIcon />} variant="contained" onClick={() => productMutation.mutate()}>Salvar produto</Button>
            </Stack>
          </Paper>
          <Paper elevation={0} sx={{ p: 2, border: '1px solid #d9e2ec' }}>
            <Stack spacing={2}>
              <TextField select label="Produto" value={movement.product_id} onChange={(event) => setMovement({ ...movement, product_id: event.target.value })} size="small">
                {(data?.items ?? []).map((item) => <MenuItem key={item.id} value={item.id}>{item.name}</MenuItem>)}
              </TextField>
              <TextField select label="Tipo" value={movement.movement_type} onChange={(event) => setMovement({ ...movement, movement_type: event.target.value })} size="small">
                {['purchase', 'adjustment_in', 'adjustment_out', 'loss', 'breakage'].map((type) => <MenuItem key={type} value={type}>{type}</MenuItem>)}
              </TextField>
              <TextField label="Quantidade" value={movement.quantity} onChange={(event) => setMovement({ ...movement, quantity: event.target.value })} size="small" />
              <TextField label="Descricao" value={movement.description} onChange={(event) => setMovement({ ...movement, description: event.target.value })} size="small" />
              <Button startIcon={<SwapVertIcon />} variant="outlined" onClick={() => movementMutation.mutate()}>Registrar movimento</Button>
            </Stack>
          </Paper>
        </Grid>
        <Grid item xs={12} md={8}>
          <DataGrid rows={(data?.items ?? []) as unknown as Record<string, unknown>[]} columns={['id', 'name', 'internal_code', 'category', 'sale_price', 'current_stock', 'minimum_stock']} />
        </Grid>
      </Grid>
    </Section>
  );
}
