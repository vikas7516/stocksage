import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Container,
  Grid,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from '@mui/material'
import ArrowBackIcon from '@mui/icons-material/ArrowBack'
import LockOutlinedIcon from '@mui/icons-material/LockOutlined'
import RefreshIcon from '@mui/icons-material/Refresh'
import { useNavigate } from 'react-router-dom'
import { API_URL } from '../lib/api'

const ADMIN_TOKEN_KEY = 'stocksage_admin_token'

export default function AdminPage() {
  const navigate = useNavigate()
  const [adminToken, setAdminToken] = useState(() => sessionStorage.getItem(ADMIN_TOKEN_KEY) || '')
  const [password, setPassword] = useState('')
  const [unlocking, setUnlocking] = useState(false)
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(Boolean(sessionStorage.getItem(ADMIN_TOKEN_KEY)))
  const [error, setError] = useState('')

  const loadOverview = async (tokenOverride) => {
    const token = tokenOverride ?? adminToken
    if (!token) {
      setLoading(false)
      return
    }
    setLoading(true)
    setError('')
    try {
      const res = await fetch(`${API_URL}/api/admin/overview`, {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (res.status === 401) {
        sessionStorage.removeItem(ADMIN_TOKEN_KEY)
        setAdminToken('')
        setData(null)
        throw new Error('Admin session expired — enter password to unlock.')
      }
      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body.detail || `Failed (${res.status})`)
      }
      setData(await res.json())
    } catch (err) {
      setError(err.message || 'Failed to load admin overview.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (adminToken) {
      loadOverview(adminToken)
    }
  }, [adminToken])

  const handleUnlock = async (e) => {
    e.preventDefault()
    if (!password) return
    setUnlocking(true)
    setError('')
    try {
      const res = await fetch(`${API_URL}/api/admin/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ password }),
      })
      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body.detail || 'Incorrect admin password.')
      }
      const json = await res.json()
      sessionStorage.setItem(ADMIN_TOKEN_KEY, json.admin_token)
      setAdminToken(json.admin_token)
      setPassword('')
    } catch (err) {
      setError(err.message || 'Unlock failed.')
    } finally {
      setUnlocking(false)
    }
  }

  const handleLock = () => {
    sessionStorage.removeItem(ADMIN_TOKEN_KEY)
    setAdminToken('')
    setData(null)
    setError('')
  }

  const tel = data?.telemetry || {}
  const recentRuns = tel.recent_runs || []
  const dbTasks = data?.recent_db_tasks || []

  return (
    <Box sx={{ minHeight: '100vh', bgcolor: '#f8fafc', py: 4 }}>
      <Container maxWidth="lg">
        <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 3 }}>
          <Box>
            <Typography variant="h4" sx={{ fontWeight: 800 }}>
              StockSage Admin & Evaluation Console
            </Typography>
            <Typography variant="body2" sx={{ color: 'text.secondary' }}>
              Operational workflow metrics, completion rates, latency & cost telemetry
            </Typography>
          </Box>
          <Stack direction="row" spacing={1}>
            {adminToken && (
              <>
                <Button variant="outlined" startIcon={<RefreshIcon />} onClick={() => loadOverview()} disabled={loading}>
                  Refresh
                </Button>
                <Button variant="outlined" color="warning" onClick={handleLock}>
                  Lock
                </Button>
              </>
            )}
            <Button variant="outlined" startIcon={<ArrowBackIcon />} onClick={() => navigate('/dashboard')}>
              Dashboard
            </Button>
          </Stack>
        </Stack>

        {!adminToken ? (
          <Card variant="outlined" sx={{ maxWidth: 420, mx: 'auto', mt: 6, borderRadius: '14px' }}>
            <CardContent sx={{ p: 3.5 }}>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1.5 }}>
                <LockOutlinedIcon color="primary" />
                <Typography variant="h6" sx={{ fontWeight: 700 }}>
                  Admin Access
                </Typography>
              </Stack>
              <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2.5 }}>
                Enter the admin password stored in Supabase to view evaluation metrics and task logs.
              </Typography>
              {error && (
                <Alert severity="error" sx={{ mb: 2, borderRadius: '8px' }}>
                  {error}
                </Alert>
              )}
              <form onSubmit={handleUnlock}>
                <TextField
                  fullWidth
                  size="small"
                  type="password"
                  label="Admin Password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  sx={{ mb: 2 }}
                  autoFocus
                />
                <Button
                  type="submit"
                  fullWidth
                  variant="contained"
                  disabled={unlocking || !password}
                >
                  {unlocking ? 'Verifying...' : 'Unlock Console'}
                </Button>
              </form>
            </CardContent>
          </Card>
        ) : loading ? (
          <Box sx={{ py: 8, textAlign: 'center' }}>
            <CircularProgress />
          </Box>
        ) : error ? (
          <Alert severity="warning" sx={{ borderRadius: '10px' }}>
            {error}
          </Alert>
        ) : (
          <>
            <Grid container spacing={2} sx={{ mb: 3 }}>
              {[
                { label: 'Tracked Runs (Session)', value: tel.total_runs ?? 0 },
                { label: 'Avg Response Time', value: `${tel.avg_response_time_ms ?? 0} ms` },
                { label: 'Agent Completion', value: `${tel.avg_completion_rate_pct ?? 0}%` },
                { label: 'Report Completeness', value: `${tel.avg_report_completeness_pct ?? 0}%` },
                { label: 'Avg Sources / Report', value: tel.avg_source_count ?? 0 },
                { label: 'Est. Cost / Report', value: `$${tel.avg_cost_usd ?? 0}` },
              ].map((stat) => (
                <Grid item xs={6} sm={4} md={2} key={stat.label}>
                  <Card variant="outlined" sx={{ borderRadius: '12px' }}>
                    <CardContent sx={{ py: 1.75 }}>
                      <Typography variant="caption" sx={{ color: 'text.secondary', fontWeight: 700 }}>
                        {stat.label}
                      </Typography>
                      <Typography variant="h6" sx={{ fontWeight: 800, mt: 0.4 }}>
                        {stat.value}
                      </Typography>
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>

            <Card variant="outlined" sx={{ borderRadius: '12px', mb: 3 }}>
              <CardContent>
                <Typography variant="h6" sx={{ fontWeight: 700, mb: 1.5 }}>
                  Recent Multi-Agent Workflow Runs
                </Typography>
                {recentRuns.length === 0 ? (
                  <Typography variant="body2" sx={{ color: 'text.secondary' }}>
                    No research workflows recorded in the current worker process yet.
                  </Typography>
                ) : (
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Ticker</TableCell>
                        <TableCell>Period</TableCell>
                        <TableCell>Latency</TableCell>
                        <TableCell>Completeness</TableCell>
                        <TableCell>Sources</TableCell>
                        <TableCell>Tokens</TableCell>
                        <TableCell>Est. Cost</TableCell>
                        <TableCell>Stance</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {recentRuns.map((run, idx) => (
                        <TableRow key={`${run.symbol}-${idx}`}>
                          <TableCell sx={{ fontWeight: 700 }}>{run.symbol}</TableCell>
                          <TableCell>{run.period.toUpperCase()}</TableCell>
                          <TableCell>{run.total_execution_ms} ms</TableCell>
                          <TableCell>{run.report_completeness_pct}%</TableCell>
                          <TableCell>{run.source_count}</TableCell>
                          <TableCell>{run.total_tokens}</TableCell>
                          <TableCell>${run.estimated_cost_usd}</TableCell>
                          <TableCell>
                            <Chip label={run.recommendation || 'N/A'} size="small" />
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                )}
              </CardContent>
            </Card>

            {dbTasks.length > 0 && (
              <Card variant="outlined" sx={{ borderRadius: '12px' }}>
                <CardContent>
                  <Typography variant="h6" sx={{ fontWeight: 700, mb: 1.5 }}>
                    Persisted Database Tasks ({dbTasks.length})
                  </Typography>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Ticker</TableCell>
                        <TableCell>Period</TableCell>
                        <TableCell>Status</TableCell>
                        <TableCell>Created</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {dbTasks.map((t) => (
                        <TableRow key={t.id}>
                          <TableCell sx={{ fontWeight: 700 }}>{t.ticker_symbol}</TableCell>
                          <TableCell>{(t.requested_period || '3mo').toUpperCase()}</TableCell>
                          <TableCell>{t.status}</TableCell>
                          <TableCell>{t.created_at ? new Date(t.created_at).toLocaleString('en-IN') : ''}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            )}
          </>
        )}
      </Container>
    </Box>
  )
}
