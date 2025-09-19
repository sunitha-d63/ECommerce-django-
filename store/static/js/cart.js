$(document).ready(function(){

  $(document).on('click', '.inc-btn, .dec-btn', function(e){
    e.preventDefault();
    var $btn = $(this);
    var pid = $btn.data('id');
    var action = $btn.hasClass('inc-btn') ? 'inc' : 'dec';

    if (!pid) return console.error('No product id on inc/dec button');

    $.get('/cart/update/' + pid + '/' + action + '/', function(data){
      if (!data || data.status !== 'success') {
        console.error('update failed', data);
        return;
      }

      if (data.quantity > 0) {
        $('#qty-' + pid).text(data.quantity);
        $('#item-total-' + pid).text('₹' + Number(data.item_total).toLocaleString('en-IN'));
      } else {
       
        $('#row-' + pid).fadeOut(200, function(){ $(this).remove(); });
      }

      $('#cart-total').text('₹' + Number(data.total).toLocaleString('en-IN'));
      if ($('#cart-count').length) $('#cart-count').text(data.cart_count);

      if (data.cart_count === 0) {
        $('.cart-table').hide();
        $('.checkout-btn').hide();
        if ($('.empty-cart').length === 0) {
          $('.table-responsive').append(`
            <div class="empty-cart text-center mt-4">
              <i class="fas fa-shopping-cart fa-3x mb-3"></i>
              <h3>Your cart is empty</h3>
              <p>Looks like you haven't added any items yet.</p>
            </div>
          `);
        }
      }
    }).fail(function(xhr, status, err){
      console.error('AJAX error (update):', status, err, xhr.responseText);
      alert('Could not update quantity — check console/network.');
    });
  });

$(document).on('click', '.remove-btn', function(e){
  e.preventDefault();
  var $btn = $(this);
  var pid = $btn.data('id');
  var $row = $btn.closest('tr');

  if (!pid) {
    console.error('No product id on remove button');
    return;
  }

  $.get('/cart/remove/' + pid + '/', function(data){
    if (!data || data.status !== 'success') {
      console.error('remove failed', data);
      return;
    }

    $row.fadeOut(200, function(){ $(this).remove(); });

    $('#cart-total').text('₹' + Number(data.total).toLocaleString('en-IN'));
    if ($('#cart-count').length) $('#cart-count').text(data.cart_count);

    if (data.cart_count === 0) {
      $('.cart-table').hide();
      $('.checkout-btn').hide();
      if ($('.empty-cart').length === 0) {
        $('.table-responsive').append(`
          <div class="empty-cart text-center mt-4">
            <i class="fas fa-shopping-cart fa-3x mb-3"></i>
            <h3>Your cart is empty</h3>
            <p>Looks like you haven't added any items yet.</p>
          </div>
        `);
      }
    }
  }).fail(function(xhr, status, err){
    console.error('AJAX error (remove):', status, err, xhr.responseText);
    alert('Could not remove item — check console/network.');
  });
});


});
