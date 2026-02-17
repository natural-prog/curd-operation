from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import Post

blog = Blueprint('blog', __name__, url_prefix='/blog')

@blog.route('/')
def index():
    """Display a list of all blog posts ordered by creation date descending."""
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('blog/index.html', posts=posts)

@blog.route('/post/<int:post_id>')
def post_detail(post_id):
    """Show a single post. Returns 404 if not found."""
    post = Post.query.get_or_404(post_id)
    return render_template('blog/detail.html', post=post)

@blog.route('/create', methods=['GET', 'POST'])
@login_required
def create_post():
    """Create a new blog post. Only logged‑in users can access this view."""
    if request.method == 'POST':
        title = request.form.get('title')
        body = request.form.get('body')
        if not title or not body:
            flash('Title and body are required.', 'danger')
            return render_template('blog/create.html')
        post = Post(title=title, body=body, author_id=current_user.id)
        db.session.add(post)
        db.session.commit()
        flash('Post created successfully.', 'success')
        return redirect(url_for('blog.post_detail', post_id=post.id))
    return render_template('blog/create.html')

@blog.route('/edit/<int:post_id>', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    """Edit an existing post. Users can only edit their own posts."""
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user.id:
        abort(403)
    if request.method == 'POST':
        title = request.form.get('title')
        body = request.form.get('body')
        if not title or not body:
            flash('Title and body are required.', 'danger')
            return render_template('blog/edit.html', post=post)
        post.title = title
        post.body = body
        db.session.commit()
        flash('Post updated successfully.', 'success')
        return redirect(url_for('blog.post_detail', post_id=post.id))
    return render_template('blog/edit.html', post=post)

@blog.route('/delete/<int:post_id>', methods=['POST'])
@login_required
def delete_post(post_id):
    """Delete a post. Only the author may delete their post."""
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user.id:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted.', 'info')
    return redirect(url_for('blog.index'))
