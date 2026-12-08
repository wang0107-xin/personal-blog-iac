


from flask import Blueprint, request
from . import db
from .models import Article, Category
from .utils import success, error, HttpCode, login_required
from .metrics import article_total, article_views_total

article_bp = Blueprint('article', __name__)




@article_bp.route('', methods=['GET'])
def list_articles():
   ###页码 条数 关键词 分类
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    keyword = request.args.get('keyword', '').strip()
    category_id = request.args.get('category_id', type=int)

    query = Article.query
    if keyword:
        query = query.filter(Article.title.like(f'%{keyword}%'))
    if category_id:
        query = query.filter(Article.category_id == category_id)

    pagination = query.order_by(Article.create_time.desc()) \
                      .paginate(page=page, per_page=per_page, error_out=False)
    return success(data={
        'list': [a.to_dict() for a in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
    })


@article_bp.route('', methods=['POST'])
@login_required
def create_article():
    """创建文章"""
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    content = data.get('content', '').strip()
    summary = data.get('summary', '').strip()
    category_id = data.get('category_id')

    if not title or not content:
        return error(HttpCode.params_error, '标题和内容不能为空')

    article = Article(
        title=title,
        content=content,
        summary=summary,
        category_id=category_id,
        author_id=request.user_id,
    )
    db.session.add(article)
    db.session.commit()
    article_total.labels(action='create').inc()
    return success('创建成功', data=article.to_dict())


@article_bp.route('/<int:article_id>', methods=['GET'])
def article_detail(article_id):
    """文章详情（阅读量 +1）"""
    article = db.session.get(Article, article_id)
    if not article:
        return error(HttpCode.params_error, '文章不存在')
    article.views += 1
    db.session.commit()
    article_views_total.inc()
    return success(data=article.to_dict())


@article_bp.route('/<int:article_id>', methods=['PUT'])
@login_required
def update_article(article_id):
    """更新文章"""
    article = db.session.get(Article, article_id)
    if not article:
        return error(HttpCode.params_error, '文章不存在')
    if article.author_id != request.user_id:
        return error(HttpCode.auth_error, '无权修改他人文章')

    data = request.get_json() or {}
    if 'title' in data:
        article.title = data['title'].strip()
    if 'content' in data:
        article.content = data['content'].strip()
    if 'summary' in data:
        article.summary = data['summary'].strip()
    if 'category_id' in data:
        article.category_id = data['category_id']
    db.session.commit()
    article_total.labels(action='update').inc()
    return success('更新成功', data=article.to_dict())


@article_bp.route('/<int:article_id>', methods=['DELETE'])
@login_required
def delete_article(article_id):
    """删除文章"""
    article = db.session.get(Article, article_id)
    if not article:
        return error(HttpCode.params_error, '文章不存在')
    if article.author_id != request.user_id:
        return error(HttpCode.auth_error, '无权删除他人文章')
    db.session.delete(article)
    db.session.commit()
    article_total.labels(action='delete').inc()
    return success('删除成功')


# ---------------- 分类 ----------------


@article_bp.route('/categories', methods=['GET'])
def list_categories():
    """分类列表"""
    categories = Category.query.all()
    return success(data={'list': [c.to_dict() for c in categories]})


@article_bp.route('/categories', methods=['POST'])
@login_required
def create_category():
    """新增分类"""
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    if not name:
        return error(HttpCode.params_error, '分类名不能为空')
    if Category.query.filter_by(name=name).first():
        return error(HttpCode.params_error, '分类已存在')
    category = Category(name=name)
    db.session.add(category)
    db.session.commit()
    return success('创建成功', data=category.to_dict())
