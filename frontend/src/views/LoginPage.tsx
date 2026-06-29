import { FormEvent, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Alert, Box, Button, Paper, Stack, TextField, Typography } from '@mui/material';
import LoginIcon from '@mui/icons-material/Login';
import { api } from '../api';

export function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState('admin@crl.local');
  const [password, setPassword] = useState('admin123');
  const [error, setError] = useState('');

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError('');
    try {
      const { data } = await api.post('/auth/login', { email, password });
      localStorage.setItem('token', data.access_token);
      navigate('/');
    } catch {
      setError('Email ou senha invalidos.');
    }
  }

  return (
    <Box sx={{ minHeight: '100vh', display: 'grid', placeItems: 'center', background: 'linear-gradient(135deg, #f6f8fb 0%, #e7f5ff 100%)', p: 2 }}>
      <Paper component="form" onSubmit={submit} elevation={0} sx={{ width: '100%', maxWidth: 420, p: 4, border: '1px solid #d9e2ec', borderRadius: 2 }}>
        <Stack spacing={2.5}>
          <Box>
            <Typography variant="h4" sx={{ fontWeight: 900 }}>
              SisMAGU
            </Typography>
            <Typography color="text.secondary">Acesse a gestao operacional.</Typography>
          </Box>
          {error && <Alert severity="error">{error}</Alert>}
          <TextField label="Email" type="email" value={email} onChange={(event) => setEmail(event.target.value)} required fullWidth />
          <TextField label="Senha" type="password" value={password} onChange={(event) => setPassword(event.target.value)} required fullWidth />
          <Button type="submit" size="large" variant="contained" startIcon={<LoginIcon />}>
            Entrar
          </Button>
        </Stack>
      </Paper>
    </Box>
  );
}
