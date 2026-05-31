import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api, getErrorMessage } from '../api/client'
import { SERVICE_OPTIONS } from '../constants/labels'
import { useToast } from '../context/ToastContext'

export default function PostForm() {
  const { id } = useParams()
  const isEdit = Boolean(id)
  const navigate = useNavigate()
  const { showToast } = useToast()
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [serviceType, setServiceType] = useState('passport')
  const [loading, setLoading] = useState(isEdit)
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    if (!isEdit) return
    api
      .get(`/posts/${id}`)
      .then(({ data }) => {
        setTitle(data.title)
        setContent(data.content)
        setServiceType(data.service_type || 'passport')
      })
      .catch((err) => showToast(getErrorMessage(err), 'error'))
      .finally(() => setLoading(false))
  }, [id, isEdit, showToast])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    try {
      const body = { title, content, service_type: serviceType }
      if (isEdit) {
        await api.put(`/posts/${id}`, body)
        showToast('Обращение обновлено', 'success')
      } else {
        const { data } = await api.post('/posts', body)
        showToast('Обращение отправлено', 'success')
        navigate(`/posts/${data.id}`)
        return
      }
      navigate(`/posts/${id}`)
    } catch (err) {
      showToast(getErrorMessage(err), 'error')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) return <p className="muted">Загрузка...</p>

  return (
    <section className="card form-card">
      <p className="breadcrumb muted">
        <Link to="/dashboard">Реестр обращений</Link>
        {isEdit && (
          <>
            <span aria-hidden="true"> / </span>
            <Link to={`/posts/${id}`}>№{id}</Link>
          </>
        )}
        <span aria-hidden="true"> / </span>
        <span>{isEdit ? 'изменение' : 'новое обращение'}</span>
      </p>
      <h1>{isEdit ? 'Изменить обращение' : 'Подать обращение'}</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Тип услуги
          <select value={serviceType} onChange={(e) => setServiceType(e.target.value)} required>
            {SERVICE_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Тема обращения
          <input value={title} onChange={(e) => setTitle(e.target.value)} required maxLength={200} />
        </label>
        <label>
          Текст обращения
          <textarea value={content} onChange={(e) => setContent(e.target.value)} required rows={8} />
        </label>
        <div className="form-actions actions">
          <button className="btn" type="submit" disabled={submitting}>
            {submitting ? 'Сохранение...' : isEdit ? 'Сохранить изменения' : 'Отправить'}
          </button>
          <Link
            className="btn btn-light"
            to={isEdit ? `/posts/${id}` : '/dashboard'}
          >
            Отмена
          </Link>
        </div>
      </form>
    </section>
  )
}
