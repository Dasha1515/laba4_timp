import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import StatusBadge from '../components/StatusBadge'
import { api, getErrorMessage } from '../api/client'
import {
  DOC_STATUS_LABELS,
  DOC_TYPE_LABELS,
  DOC_TYPE_OPTIONS,
  SERVICE_LABELS,
  STATUS_LABELS,
  STATUS_OPTIONS,
} from '../constants/labels'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'

export default function PostDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()
  const { showToast } = useToast()
  const [post, setPost] = useState(null)
  const [documents, setDocuments] = useState([])
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [docSubmitting, setDocSubmitting] = useState(false)
  const [docType, setDocType] = useState('passport_scan')
  const [docTitle, setDocTitle] = useState('')
  const [docFileName, setDocFileName] = useState('')

  const isOwner = post && user && post.author_id === user.id

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const [postRes, docsRes, historyRes] = await Promise.all([
        api.get(`/posts/${id}`),
        api.get(`/posts/${id}/documents`),
        api.get(`/posts/${id}/history`),
      ])
      setPost(postRes.data)
      setDocuments(docsRes.data)
      setHistory(historyRes.data)
    } catch (err) {
      setPost(null)
      setDocuments([])
      setHistory([])
      showToast(getErrorMessage(err), 'error')
    } finally {
      setLoading(false)
    }
  }, [id, showToast])

  useEffect(() => {
    load()
  }, [load])

  const addDocument = async (e) => {
    e.preventDefault()
    setDocSubmitting(true)
    try {
      await api.post(`/posts/${id}/documents`, {
        doc_type: docType,
        title: docTitle.trim(),
        file_name: docFileName.trim() || `${docType}.pdf`,
      })
      setDocTitle('')
      setDocFileName('')
      showToast('Документ добавлен в комплект', 'success')
      load()
    } catch (err) {
      showToast(getErrorMessage(err), 'error')
    } finally {
      setDocSubmitting(false)
    }
  }

  const deleteDocument = async (docId) => {
    if (!window.confirm('Удалить документ из комплекта?')) return
    try {
      await api.delete(`/posts/${id}/documents/${docId}`)
      showToast('Документ удалён', 'success')
      load()
    } catch (err) {
      showToast(getErrorMessage(err), 'error')
    }
  }

  const changeStatus = async (newStatus) => {
    try {
      const { data } = await api.patch(`/posts/${id}/status`, { status: newStatus })
      setPost(data)
      showToast('Статус обновлён', 'success')
      load()
    } catch (err) {
      showToast(getErrorMessage(err), 'error')
    }
  }

  const deletePost = async () => {
    if (!window.confirm('Удалить обращение без возможности восстановления?')) return
    try {
      await api.delete(`/posts/${id}`)
      showToast('Обращение удалено', 'success')
      navigate('/dashboard')
    } catch (err) {
      showToast(getErrorMessage(err), 'error')
    }
  }

  if (loading) {
    return (
      <section className="card">
        <p className="muted">Загрузка обращения...</p>
      </section>
    )
  }

  if (!post) {
    return (
      <section className="card">
        <p className="muted">Обращение не найдено.</p>
        <Link to="/dashboard">← К реестру обращений</Link>
      </section>
    )
  }

  return (
    <div className="post-detail-page">
      <div className="post-detail-toolbar">
        <p className="breadcrumb muted">
          <Link to="/dashboard">Реестр обращений</Link>
          <span aria-hidden="true"> / </span>
          <span>№{post.id}</span>
        </p>
        <div className="actions post-detail-actions">
          {isOwner && (
            <Link className="btn" to={`/posts/${id}/edit`}>
              Изменить
            </Link>
          )}
          <button className="btn btn-danger" type="button" onClick={deletePost}>
            Удалить
          </button>
        </div>
      </div>

      {!isOwner && (
        <p className="page-hint muted">Просмотр чужого обращения — редактирование недоступно.</p>
      )}

      <article className="card post-detail-card">
        <header className="post-detail-header">
          <div className="post-card-head">
            <h1>{post.title}</h1>
            <div className="badges">
              {isOwner && <span className="badge badge-mine">Моё</span>}
              <StatusBadge status={post.status} />
              <span className="badge badge-service">{SERVICE_LABELS[post.service_type]}</span>
            </div>
          </div>
          <dl className="post-meta-dl">
            <div>
              <dt>Номер</dt>
              <dd>№{post.id}</dd>
            </div>
            <div>
              <dt>Автор</dt>
              <dd>{post.author?.username || '—'}</dd>
            </div>
            <div>
              <dt>Подано</dt>
              <dd>{new Date(post.created_at).toLocaleString()}</dd>
            </div>
            <div>
              <dt>Услуга</dt>
              <dd>{SERVICE_LABELS[post.service_type]}</dd>
            </div>
          </dl>
        </header>

        <section className="post-detail-block">
          <h2 className="post-detail-block-title">Текст обращения</h2>
          <p className="post-body">{post.content}</p>
        </section>

        <section className="post-detail-block post-detail-block--compact">
          {isOwner ? (
            <label className="status-change">
              Статус обработки
              <select value={post.status} onChange={(e) => changeStatus(e.target.value)}>
                {STATUS_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
            </label>
          ) : (
            <p className="meta">
              Статус: <strong>{STATUS_LABELS[post.status] || post.status}</strong>
            </p>
          )}
        </section>

        <section className="post-detail-block post-detail-docs" id="documents">
          <div className="post-detail-block-head">
            <h2 className="post-detail-block-title">Документы к обращению</h2>
            <span className="muted post-detail-doc-count">
              {documents.length === 0
                ? 'нет приложений'
                : documents.length === 1
                  ? '1 файл'
                  : `${documents.length} файла`}
            </span>
          </div>

          {documents.length === 0 ? (
            <p className="muted post-detail-docs-empty">
              {isOwner
                ? 'Прикрепите сканы паспорта, заявления и другие файлы, необходимые для рассмотрения.'
                : 'К этому обращению документы не прикреплены.'}
            </p>
          ) : (
            <ul className="doc-list">
              {documents.map((d) => (
                <li key={d.id} className="doc-item">
                  <div className="doc-item-head">
                    <strong>{d.title}</strong>
                    <span className={`badge badge-doc-${d.verification_status}`}>
                      {DOC_STATUS_LABELS[d.verification_status]}
                    </span>
                  </div>
                  <p className="meta">
                    {DOC_TYPE_LABELS[d.doc_type]} · {d.file_name || 'файл не указан'}
                  </p>
                  {d.officer_note && <p className="doc-note">{d.officer_note}</p>}
                  {isOwner && d.verification_status === 'pending' && (
                    <div className="doc-item-actions">
                      <button className="btn btn-link" type="button" onClick={() => deleteDocument(d.id)}>
                        Удалить
                      </button>
                    </div>
                  )}
                </li>
              ))}
            </ul>
          )}

          {isOwner && (
            <form className="doc-upload-form" onSubmit={addDocument}>
              <h3 className="post-detail-block-subtitle">Добавить документ</h3>
              <div className="doc-upload-grid">
                <label>
                  Тип
                  <select value={docType} onChange={(e) => setDocType(e.target.value)} required>
                    {DOC_TYPE_OPTIONS.map((o) => (
                      <option key={o.value} value={o.value}>
                        {o.label}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Название
                  <input
                    value={docTitle}
                    onChange={(e) => setDocTitle(e.target.value)}
                    placeholder="Например: Паспорт, стр. 2–3"
                    required
                  />
                </label>
                <label>
                  Имя файла
                  <input
                    value={docFileName}
                    onChange={(e) => setDocFileName(e.target.value)}
                    placeholder="passport.pdf"
                  />
                </label>
              </div>
              <button className="btn" type="submit" disabled={docSubmitting}>
                {docSubmitting ? 'Сохранение...' : 'Прикрепить документ'}
              </button>
            </form>
          )}
        </section>
      </article>

      {history.length > 0 && (
        <section className="card">
          <h2>История статусов</h2>
          <ul className="history-list">
            {history.map((h) => (
              <li key={h.id}>
                {STATUS_LABELS[h.old_status] || h.old_status} →{' '}
                <strong>{STATUS_LABELS[h.new_status] || h.new_status}</strong>
                <span className="meta"> · {new Date(h.created_at).toLocaleString()}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  )
}
